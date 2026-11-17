import random
from typing import Dict

class PhysicalChannelSecurity:
    def __init__(self):
        # device_id -> PIN de 4 dígitos exibido na tela física da sala
        self.challenges: Dict[str, str] = {}

    def create_challenge(self, device_id: str) -> str:
        pin = f"{random.randint(1000, 9999)}"
        self.challenges[device_id] = pin
        return pin

    def verify(self, device_id: str, pin_attempt: str) -> bool:
        expected = self.challenges.get(device_id)
        if expected and expected == pin_attempt.strip():
            del self.challenges[device_id]
            return True
        return False