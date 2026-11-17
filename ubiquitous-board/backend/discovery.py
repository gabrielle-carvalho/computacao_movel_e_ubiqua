import asyncio
import time
from typing import Dict, Callable, Awaitable

LEASE_DURATION = 10.0  # segundos

class DiscoveryService:
    def __init__(self, on_change: Callable[[], Awaitable[None]]):
        self.devices: Dict[str, dict] = {}
        self.on_change = on_change

    async def register_or_renew(self, device_id: str, name: str, role: str) -> dict:
        now = time.time()
        is_new = device_id not in self.devices

        if is_new:
            self.devices[device_id] = {
                "id": device_id,
                "name": name,
                "role": role,
                "paired": False,
                "expires_at": now + LEASE_DURATION
            }
            await self.on_change()
        else:
            self.devices[device_id]["expires_at"] = now + LEASE_DURATION

        return self.devices[device_id]

    async def set_paired(self, device_id: str):
        if device_id in self.devices:
            self.devices[device_id]["paired"] = True
            await self.on_change()

    def is_paired(self, device_id: str) -> bool:
        dev = self.devices.get(device_id)
        return bool(dev and dev.get("paired") and dev["expires_at"] > time.time())

    def get_active_devices(self) -> list:
        now = time.time()
        return [
            {
                "id": d["id"],
                "name": d["name"],
                "role": d["role"],
                "paired": d["paired"],
                "ttl": round(max(0.0, d["expires_at"] - now), 1)
            }
            for d in self.devices.values()
            if d["expires_at"] > now
        ]

    async def garbage_collector(self):
        """Remove nós cujo lease expirou sem exigir mensagem de desconexão."""
        while True:
            await asyncio.sleep(1.0)
            now = time.time()
            expired = [did for did, d in self.devices.items() if d["expires_at"] <= now]
            if expired:
                for did in expired:
                    del self.devices[did]
                await self.on_change()