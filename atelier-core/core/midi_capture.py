"""
midi_capture.py
---------------
Bagli USB/MIDI klavyelerden veya dijital piyanodan gelen NoteOn mesajlarini dinler,
frekans (Hz) ve velocity hesaplayarak EventBus uzerinden "note_onset" olarak yayinlar.
Akustik mikrofon analizine kiyasla sifir gecikme ve kusursuz nota tespiti saglar.
"""

from __future__ import annotations

import asyncio
from typing import Optional

from core.event_bus import EventBus


def midi_note_to_freq(midi_note: int) -> float:
    """MIDI nota numarasini (0..127) Hz frekansina cevirir (A4 = 69 = 440Hz)."""
    return 440.0 * (2.0 ** ((midi_note - 69) / 12.0))


class MidiCapture:
    def __init__(self, bus: EventBus, port_name: Optional[str] = None):
        self.bus = bus
        self.port_name = port_name
        self._running = False

    def list_ports(self) -> list[str]:
        try:
            import mido
            return mido.get_input_names()
        except Exception as e:
            print(f"[midi_capture] Portlar listelenemedi: {e}")
            return []

    def run(self) -> None:
        try:
            import mido
        except ImportError:
            print("[midi_capture] 'mido' veya 'python-rtmidi' paketi yuklu degil. MIDI devre disi.")
            print("[midi_capture] Yüklemek icin: pip install mido python-rtmidi")
            return

        ports = mido.get_input_names()
        if not ports:
            print("[midi_capture] Hata: Bagli MIDI giris cihazi bulunamadi.")
            return

        selected_port = self.port_name if self.port_name in ports else ports[0]
        print(f"[midi_capture] MIDI portu aciliyor: '{selected_port}'")

        loop = asyncio.get_event_loop()
        self._running = True

        try:
            with mido.open_input(selected_port) as inport:
                for msg in inport:
                    if not self._running:
                        break
                    if msg.type == 'note_on' and msg.velocity > 0:
                        pitch_hz = midi_note_to_freq(msg.note)
                        velocity = msg.velocity / 127.0
                        asyncio.run_coroutine_threadsafe(
                            self.bus.publish("note_onset", {
                                "pitch_hz": pitch_hz,
                                "velocity": velocity,
                                "midi_note": msg.note,
                            }),
                            loop
                        )
        except Exception as e:
            print(f"[midi_capture] MIDI hatasi: {e}")

    def stop(self) -> None:
        self._running = False
