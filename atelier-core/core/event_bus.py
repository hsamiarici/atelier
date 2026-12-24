"""
event_bus.py
------------
Cekirdegin kalbi. Tum modul(ler) buraya event basar (publish),
buraya abone olur (subscribe). Hicbir sey diske yazilmaz --
sadece runtime bellekte akar. Bu, "kaydedilemez, tekrar edilemez"
prensibinin mimari karsiligidir.

Kullanim:
    bus = EventBus()
    bus.subscribe("note_played", my_handler)
    await bus.publish("note_played", {"pitch": 440.0, "velocity": 0.8})
"""

from __future__ import annotations

import asyncio
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, DefaultDict, List

Handler = Callable[["Event"], Awaitable[None] | None]


@dataclass
class Event:
    """Tek bir olay. type=='note_played', 'breath_cycle', 'makam_detected' vb."""

    type: str
    payload: dict = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {"type": self.type, "payload": self.payload, "timestamp": self.timestamp}


class EventBus:
    """Async pub-sub. Hafif, bagimliliksiz, hicbir seyi persist etmez."""

    def __init__(self) -> None:
        self._subscribers: DefaultDict[str, List[Handler]] = defaultdict(list)
        self._wildcard_subscribers: List[Handler] = []

    def subscribe(self, event_type: str, handler: Handler) -> None:
        """Belirli bir event turune abone ol. event_type='*' ile hepsine abone olunabilir."""
        if event_type == "*":
            self._wildcard_subscribers.append(handler)
        else:
            self._subscribers[event_type].append(handler)

    def unsubscribe(self, event_type: str, handler: Handler) -> None:
        target = self._wildcard_subscribers if event_type == "*" else self._subscribers[event_type]
        if handler in target:
            target.remove(handler)

    async def publish(self, event_type: str, payload: dict | None = None) -> None:
        event = Event(type=event_type, payload=payload or {})
        handlers = list(self._subscribers.get(event_type, [])) + list(self._wildcard_subscribers)
        for handler in handlers:
            result = handler(event)
            if asyncio.iscoroutine(result):
                await result

    def handler_count(self, event_type: str) -> int:
        return len(self._subscribers.get(event_type, [])) + len(self._wildcard_subscribers)
