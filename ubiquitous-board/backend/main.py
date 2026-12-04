import asyncio
import socket
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from discovery import DiscoveryService
from tuple_space import TupleSpaceAndBroker
from security import PhysicalChannelSecurity
from adaptation import build_adapted_view

app = FastAPI()
space = TupleSpaceAndBroker()
security = PhysicalChannelSecurity()
clients: dict[WebSocket, dict] = {}

def get_lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()

async def broadcast_state():
    raw_state = {
        "devices": discovery.get_active_devices(),
        "tuples": space.rd(),
        "pending_pins": security.challenges
    }
    for ws, ctx in list(clients.items()):
        try:
            adapted = build_adapted_view(raw_state, ctx)
            await ws.send_json({"type": "state_sync", "payload": adapted})
        except Exception:
            pass

discovery = DiscoveryService(on_change=broadcast_state)

@app.on_event("startup")
async def on_startup():
    asyncio.create_task(discovery.garbage_collector())

@app.get("/api/cooltown-beacon")
async def cooltown_beacon():
    ip = get_lan_ip()
    return {"join_url": f"http://{ip}:8000/?role=mobile"}

@app.websocket("/ws")
async def ws_handler(ws: WebSocket):
    await ws.accept()
    role = ws.query_params.get("role", "mobile")
    clients[ws] = {"role": role, "bandwidth": "high"}
    device_id = None
    await broadcast_state()

    try:
        while True:
            msg = await ws.receive_json()
            action = msg.get("action")

            if action == "register":
                device_id = msg["device_id"]
                role = msg.get("role", "mobile")
                clients[ws]["role"] = role
                clients[ws]["bandwidth"] = msg.get("bandwidth", "high")
                await discovery.register_or_renew(device_id, msg.get("name", "Nó"), role)
                space.subscribe(ws)
                await space.publish_event("JOIN", f"{msg.get('name', 'Nó')} entrou no ambiente.")
                await broadcast_state()

            elif action == "heartbeat" and device_id:
                await discovery.register_or_renew(device_id, msg.get("name", ""), msg.get("role", "mobile"))

            elif action == "set_context":
                clients[ws]["bandwidth"] = msg.get("bandwidth", "high")
                await broadcast_state()

            elif action == "request_pin" and device_id:
                security.create_challenge(device_id)
                await broadcast_state()

            elif action == "confirm_pin" and device_id:
                if security.verify(device_id, msg.get("pin", "")):
                    await discovery.set_paired(device_id)
                    await ws.send_json({"type": "pair_result", "ok": True})
                else:
                    await ws.send_json({"type": "pair_result", "ok": False})

            elif action == "tuple_out" and device_id:
                if not discovery.is_paired(device_id):
                    await ws.send_json({"type": "error", "message": "Pareamento físico obrigatório."})
                    continue
                author = discovery.devices[device_id]["name"]
                kind = msg.get("kind", "nota")
                content = msg.get("content", "").strip()
                if content:
                    space.out(kind, content, author)
                    label = "disparou eSquirt URL" if kind == "squirt_url" else "publicou nota"
                    await space.publish_event("TUPLE_OUT", f"{author} {label}.")
                    await broadcast_state()

            elif action == "tuple_in" and device_id:
                if not discovery.is_paired(device_id):
                    await ws.send_json({"type": "error", "message": "Pareamento físico obrigatório."})
                    continue
                removed = space.take(msg.get("tuple_id", ""))
                if removed:
                    author = discovery.devices[device_id]["name"]
                    await space.publish_event("TUPLE_IN", f"{author} consumiu (IN) tupla #{removed['id']}.")
                    await broadcast_state()

    except WebSocketDisconnect:
        pass
    finally:
        space.unsubscribe(ws)
        clients.pop(ws, None)

app.mount("/static", StaticFiles(directory="../frontend"), name="static")

@app.get("/")
async def index():
    return FileResponse("../frontend/index.html")