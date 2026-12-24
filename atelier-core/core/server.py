"""
server.py
---------
EventBus'taki her seyi WebSocket uzerinden baglı client'lara (Three.js,
tarayici tabanli gorseller) canli yayinlar. Hicbir yayin diske yazilmaz,
gecmisi tutulmaz -- sadece o an baglı olanlar gorur.

Frontend tarafinda:
    const ws = new WebSocket("ws://localhost:8765");
    ws.onmessage = (msg) => {
        const event = JSON.parse(msg.data);
        // event.type === "note_onset" | "audio_frame" | ...
    };
"""

from __future__ import annotations

import asyncio
import json
from typing import Set

import websockets
from websockets.server import WebSocketServerProtocol

from core.event_bus import Event, EventBus

HOST = "localhost"
PORT = 8765


class WebSocketBridge:
    def __init__(self, bus: EventBus):
        self.bus = bus
        self._clients: Set[WebSocketServerProtocol] = set()
        # Bus'taki her seye abone ol, gelen her event'i baglı client'lara ilet
        self.bus.subscribe("*", self._on_event)

    async def _on_event(self, event: Event) -> None:
        if not self._clients:
            return
        message = json.dumps(event.to_dict())
        # Kopan/kapanan baglantilara yazmaya calisip hata almamak icin gather+return_exceptions
        await asyncio.gather(
            *(client.send(message) for client in self._clients),
            return_exceptions=True,
        )

    async def _handle_client(self, websocket: WebSocketServerProtocol) -> None:
        self._clients.add(websocket)
        print(f"[server] client baglandi ({len(self._clients)} aktif)")
        try:
            async for _ in websocket:
                pass  # simdilik client'tan gelen mesaj beklenmiyor, sadece yayin var
        finally:
            self._clients.discard(websocket)
            print(f"[server] client ayrildi ({len(self._clients)} aktif)")

    async def serve(self) -> None:
        async with websockets.serve(self._handle_client, HOST, PORT):
            print(f"[server] ws://{HOST}:{PORT} dinleniyor...")
            await asyncio.Future()  # sonsuza kadar calis
