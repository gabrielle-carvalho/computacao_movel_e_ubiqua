def build_adapted_view(raw_state: dict, context: dict) -> dict:
    bandwidth = context.get("bandwidth", "high")
    role = context.get("role", "mobile")
    tuples = raw_state.get("tuples", [])

    # Modo Baixa Banda (19.6): suprime metadados, autores e limita payload
    if bandwidth == "low":
        return {
            "mode": "low-bandwidth",
            "active_devices_count": len(raw_state.get("devices", [])),
            "tuples": [
                {"id": t["id"], "kind": t["kind"], "content": t["content"][:60]}
                for t in tuples[:5]
            ]
        }

    # Visão do Projetor (19.7 Cooltown): exibe painel completo da sala e PINs ativos
    if role == "projector":
        return {
            "mode": "projector",
            "devices": raw_state.get("devices", []),
            "tuples": tuples,
            "pending_pins": raw_state.get("pending_pins", {})
        }

    # Visão Mobile: compacta lista de dispositivos e foca nas tuplas para interação
    return {
        "mode": "mobile",
        "active_devices_count": len(raw_state.get("devices", [])),
        "tuples": tuples[:10]
    }