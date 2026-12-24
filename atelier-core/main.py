"""
main.py
-------
Cekirdegi ayaga kaldirir: EventBus + AudioCapture + WebSocketBridge.

Calistirma:
    python main.py                 -> gercek mikrofonla
    python main.py --simulate      -> mikrofonsuz, test sinyaliyle (kod dogrulama icin)
"""

from __future__ import annotations

import argparse
import asyncio
import threading

from core.audio_capture import AudioCapture
from core.breath_detector import BreathDetector
from core.event_bus import EventBus
from core.midi_capture import MidiCapture
from core.server import WebSocketBridge


async def _print_events_for_debug(bus: EventBus) -> None:
    """Gelistirme asamasinda terminalde ne oldugunu gormek icin basit bir logger."""

    async def handler(event):
        if event.type == "note_onset":
            payload = event.payload
            pitch = payload.get("pitch_hz")
            pitch_str = f"{pitch:.1f}Hz" if pitch else "?"
            print(f"  [nota] pitch={pitch_str} velocity={payload.get('velocity', 0):.2f}")
        elif event.type == "breath_cycle":
            payload = event.payload
            print(f"  [nefes] faz={payload.get('phase')} derinlik={payload.get('depth',0):.2f} bpm={payload.get('bpm')}")

    bus.subscribe("note_onset", handler)
    bus.subscribe("breath_cycle", handler)


async def run_simulated() -> None:
    print("=== SIMULASYON MODU (mikrofon yok, test sinyali) ===")
    bus = EventBus()
    await _print_events_for_debug(bus)
    capture = AudioCapture(bus)
    await capture.run_simulated(duration_sec=3.0)
    print("=== simulasyon bitti ===")


async def run_live(calibrate: bool = False, use_midi: bool = False) -> None:
    bus = EventBus()
    await _print_events_for_debug(bus)

    bridge = WebSocketBridge(bus)
    capture = AudioCapture(bus)
    breath_detector = BreathDetector(bus)

    if calibrate:
        capture.calibrate(duration_sec=3.0)

    if use_midi:
        midi_cap = MidiCapture(bus)
        midi_thread = threading.Thread(target=midi_cap.run, daemon=True)
        midi_thread.start()

    # sounddevice callback'i blocking oldugu icin ayri thread'de calistiriyoruz
    audio_thread = threading.Thread(target=capture.run, daemon=True)
    audio_thread.start()

    await bridge.serve()


def main() -> None:
    parser = argparse.ArgumentParser(description="Atelier Core - canli ses/MIDI event cekirdegi")
    parser.add_argument("--simulate", action="store_true", help="Mikrofonsuz test modu")
    parser.add_argument("--calibrate", action="store_true", help="Ortam dip gurultusunu dinleyerek esik kalibre et")
    parser.add_argument("--midi", action="store_true", help="MIDI klavye dinlemeyi de aktif et")
    args = parser.parse_args()

    if args.simulate:
        asyncio.run(run_simulated())
    else:
        asyncio.run(run_live(calibrate=args.calibrate, use_midi=args.midi))


if __name__ == "__main__":
    main()

