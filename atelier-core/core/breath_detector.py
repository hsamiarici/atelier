"""
breath_detector.py
------------------
Mikrofon RMS enerji zarfını takip ederek yavaş beden nefesi ritmini (inhalation / exhalation)
tespit eder ve EventBus üzerinden "breath_cycle" olayı olarak yayınlar.

Olay Yapısı:
  {
      "phase": "inhale" | "exhale",
      "depth": 0.0 .. 1.0,
      "bpm": float
  }
"""

from __future__ import annotations

import asyncio
import time
from typing import Optional

from core.event_bus import Event, EventBus


class BreathDetector:
    def __init__(self, bus: EventBus, smooth_factor: float = 0.92):
        self.bus = bus
        self.smooth_factor = smooth_factor
        self.current_envelope = 0.0
        self.prev_envelope = 0.0
        self.direction = 0  # +1: inhale (yükseliyor), -1: exhale (düşüyor)
        self.last_phase_change_time = time.time()
        self.phase_durations: list[float] = []

        # EventBus'taki audio_frame olaylarına abone ol
        self.bus.subscribe("audio_frame", self._on_audio_frame)

    async def _on_audio_frame(self, event: Event) -> None:
        rms = event.payload.get("rms", 0.0)
        # Zarf yumuşatma (Low-pass IIR filter)
        self.current_envelope = self.smooth_factor * self.current_envelope + (1.0 - self.smooth_factor) * rms

        diff = self.current_envelope - self.prev_envelope
        self.prev_envelope = self.current_envelope

        now = time.time()
        dt = now - self.last_phase_change_time

        # Minimum faz süresi (en az 1.5 saniye sürsün ki gürültüden etkilenmesin)
        if dt > 1.5:
            new_direction = 0
            if diff > 0.002:
                new_direction = 1  # Nefes alma (inhale)
            elif diff < -0.002:
                new_direction = -1 # Nefes verme (exhale)

            if new_direction != 0 and new_direction != self.direction:
                self.direction = new_direction
                self.last_phase_change_time = now
                self.phase_durations.append(dt)
                if len(self.phase_durations) > 6:
                    self.phase_durations.pop(0)

                avg_half_cycle = sum(self.phase_durations) / len(self.phase_durations)
                bpm = 60.0 / (avg_half_cycle * 2.0) if avg_half_cycle > 0 else 6.0

                phase_str = "inhale" if self.direction == 1 else "exhale"
                await self.bus.publish("breath_cycle", {
                    "phase": phase_str,
                    "depth": min(1.0, self.current_envelope * 10.0),
                    "bpm": round(bpm, 1),
                })
