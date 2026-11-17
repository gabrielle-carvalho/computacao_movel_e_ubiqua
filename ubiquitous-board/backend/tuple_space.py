import time
import uuid
from typing import Dict, Set, List, Optional
from fastapi import WebSocket

class TupleSpaceAndBroker:
    def __init__(self):
        # Espaço de tuplas persistente: lista de tuplas estruturadas
        self.tuples: List[dict] = []
        # Assinantes de eventos efêmeros (Pub/Sub)
        self.subscribers: Set[WebSocket] = set()

    def subscribe(self, ws: WebSocket):
        self.subscribers.add(ws)

    def unsubscribe(self, ws: WebSocket):
        self.subscribers.discard(ws)

    async def publish_event(self, event_type: str, summary: str):
        """Entrega imediata apenas para quem está conectado no momento."""
        msg = {"type": "ephemeral_event", "event": event_type, "summary": summary}
        for ws in list(self.subscribers):
            try:
                await ws.send_json(msg)
            except Exception:
                self.unsubscribe(ws)

    def out(self, kind: str, content: str, author: str) -> dict:
        """Operação OUT: escreve uma tupla persistente no espaço compartilhado."""
        item = {
            "id": str(uuid.uuid4())[:6],
            "kind": kind,        # 'squirt_url' | 'nota' | 'tarefa'
            "content": content,
            "author": author,
            "timestamp": time.strftime("%H:%M:%S")
        }
        self.tuples.insert(0, item)
        return item

    def rd(self, kind: Optional[str] = None) -> List[dict]:
        """Operação RD: lê tuplas sem removê-las do espaço."""
        if not kind or kind == "all":
            return list(self.tuples)
        return [t for t in self.tuples if t["kind"] == kind]

    def take(self, tuple_id: str) -> Optional[dict]:
        """Operação IN (take): lê e remove atomicamente a tupla do espaço."""
        for i, t in enumerate(self.tuples):
            if t["id"] == tuple_id:
                return self.tuples.pop(i)
        return None