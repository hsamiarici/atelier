"""
audio_capture.py
-----------------
Canli mikrofon girisini yakalar, her blokta:
  - RMS (dinamik/velocity)
  - Onset (yeni bir vurus/nota basildi mi)
  - Pitch (autocorrelation tabanli, hafif -- aubio/crepe gibi agir
    bagimliliklar yok, RTX 5070 laptopta CPU tarafinda sorunsuz calisir)
hesaplar ve EventBus'a "note_onset" / "audio_frame" olarak basar.

Gercek mikrofon icin: AudioCapture.run()
Test/simulasyon icin: AudioCapture.run_simulated() (sinyal uretir, mikrofon gerektirmez)
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

import numpy as np

from core.event_bus import EventBus

SAMPLE_RATE = 44100
BLOCK_SIZE = 2048          # ~46ms @ 44.1kHz -- tepki suresi ile analiz kalitesi arasi denge
ONSET_THRESHOLD = 0.12     # spectral flux esigi, kendi mikrofon/ortamina gore ayarlanacak
MIN_FREQ = 60.0            # piyano en pes ~27Hz ama pratikte 60Hz alti gurultu
MAX_FREQ = 2000.0


@dataclass
class FrameFeatures:
    rms: float
    pitch_hz: float | None
    is_onset: bool


class AudioCapture:
    def __init__(self, bus: EventBus, sample_rate: int = SAMPLE_RATE, block_size: int = BLOCK_SIZE):
        self.bus = bus
        self.sample_rate = sample_rate
        self.block_size = block_size
        self._prev_spectrum: np.ndarray | None = None
        self._running = False
        self.onset_threshold = ONSET_THRESHOLD
        self.noise_floor_rms = 0.005

    # ---------- Analiz ----------

    def _estimate_pitch(self, block: np.ndarray) -> float | None:
        """Basit autocorrelation ile temel frekans tahmini."""
        windowed = block * np.hanning(len(block))
        corr = np.correlate(windowed, windowed, mode="full")
        corr = corr[len(corr) // 2:]

        min_lag = int(self.sample_rate / MAX_FREQ)
        max_lag = int(self.sample_rate / MIN_FREQ)
        if max_lag >= len(corr):
            return None

        search = corr[min_lag:max_lag]
        if len(search) == 0 or np.max(search) <= 0:
            return None

        peak_lag = min_lag + int(np.argmax(search))
        if peak_lag == 0:
            return None

        freq = self.sample_rate / peak_lag
        return float(freq)

    def _detect_onset(self, block: np.ndarray) -> bool:
        """Spectral flux: spektrumdaki ani pozitif degisim = yeni vurus."""
        spectrum = np.abs(np.fft.rfft(block))
        spectrum = spectrum / (np.max(spectrum) + 1e-9)

        if self._prev_spectrum is None:
            self._prev_spectrum = spectrum
            return False

        flux = np.sum(np.maximum(spectrum - self._prev_spectrum, 0))
        self._prev_spectrum = spectrum
        return flux > self.onset_threshold

    def calibrate(self, duration_sec: float = 3.0) -> float:
        """Ortam gurbultusunu dinleyerek optimum ONSET_THRESHOLD belirler."""
        import sounddevice as sd
        print(f"[audio_capture] Ortam dip gurultusu {duration_sec} saniye boyunca dinleniyor... Lutfen sessiz olun.")
        recording = sd.rec(int(duration_sec * self.sample_rate), samplerate=self.sample_rate, channels=1)
        sd.wait()
        
        fluxes = []
        rms_vals = []
        prev_spec = None
        
        for start in range(0, len(recording) - self.block_size, self.block_size):
            blk = recording[start:start + self.block_size, 0]
            rms = float(np.sqrt(np.mean(blk ** 2)))
            rms_vals.append(rms)
            
            spec = np.abs(np.fft.rfft(blk))
            spec = spec / (np.max(spec) + 1e-9)
            if prev_spec is not None:
                flx = np.sum(np.maximum(spec - prev_spec, 0))
                fluxes.append(flx)
            prev_spec = spec
            
        max_flux = float(np.max(fluxes)) if fluxes else 0.1
        mean_rms = float(np.mean(rms_vals)) if rms_vals else 0.01
        
        self.onset_threshold = max(0.08, max_flux * 1.6)
        self.noise_floor_rms = max(0.005, mean_rms * 1.5)
        
        print(f"[audio_capture] Kalibrasyon tamamlandi: ONSET_THRESHOLD={self.onset_threshold:.3f}, Noise Floor RMS={self.noise_floor_rms:.4f}")
        return self.onset_threshold

    def analyze_block(self, block: np.ndarray) -> FrameFeatures:
        rms = float(np.sqrt(np.mean(block ** 2)))
        is_onset = self._detect_onset(block)
        pitch = self._estimate_pitch(block) if rms > self.noise_floor_rms * 1.5 else None
        return FrameFeatures(rms=rms, pitch_hz=pitch, is_onset=is_onset)


    # ---------- Yayin ----------

    async def _publish_frame(self, features: FrameFeatures) -> None:
        await self.bus.publish("audio_frame", {
            "rms": features.rms,
            "pitch_hz": features.pitch_hz,
        })
        if features.is_onset:
            await self.bus.publish("note_onset", {
                "pitch_hz": features.pitch_hz,
                "velocity": min(features.rms * 4.0, 1.0),  # kaba normalizasyon, kalibre edilecek
            })

    # ---------- Gercek mikrofon (kullanicinin kendi makinesinde) ----------

    def run(self) -> None:
        """Gercek mikrofonla calistir. sounddevice + asyncio event loop gerektirir."""
        import sounddevice as sd

        loop = asyncio.get_event_loop()
        self._running = True

        def callback(indata, frames, time_info, status):
            if status:
                print(f"[audio_capture] status: {status}")
            mono = indata[:, 0] if indata.ndim > 1 else indata
            features = self.analyze_block(mono.copy())
            asyncio.run_coroutine_threadsafe(self._publish_frame(features), loop)

        with sd.InputStream(
            samplerate=self.sample_rate,
            blocksize=self.block_size,
            channels=1,
            callback=callback,
        ):
            print("[audio_capture] mikrofon dinleniyor... (Ctrl+C ile durdur)")
            while self._running:
                sd.sleep(100)

    def stop(self) -> None:
        self._running = False

    # ---------- Simulasyon (mikrofonsuz test icin) ----------

    async def run_simulated(self, duration_sec: float = 3.0) -> None:
        """
        Mikrofon olmadan test icin: artan frekansli bir dizi "nota" uretir,
        pitch/onset tespitinin dogru calistigini dogrular.
        """
        test_notes_hz = [261.63, 293.66, 329.63, 349.23, 392.00]  # C4 D4 E4 F4 G4
        samples_per_note = int(self.sample_rate * (duration_sec / len(test_notes_hz)))

        for freq in test_notes_hz:
            t = np.linspace(0, samples_per_note / self.sample_rate, samples_per_note, endpoint=False)
            tone = 0.5 * np.sin(2 * np.pi * freq * t)
            tone += 0.02 * np.random.randn(len(tone))  # gercekci gurultu

            for start in range(0, len(tone) - self.block_size, self.block_size):
                block = tone[start:start + self.block_size].astype(np.float32)
                features = self.analyze_block(block)
                await self._publish_frame(features)
                await asyncio.sleep(0.001)  # event loop'a nefes aldir
