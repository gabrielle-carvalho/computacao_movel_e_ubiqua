import { detectRole, ContextSensor } from "./context.js";
import { UbiquitousSocket } from "./network.js";
import { bindTupleControls, renderTupleCard } from "./esquirt_ui.js";

const role = detectRole();
const deviceId = "no-" + Math.random().toString(36).substring(2, 6);
let isPaired = false;

document.getElementById("role-tag").textContent = `[${role.toUpperCase()}]`;
document.getElementById(role === "projector" ? "projector-view" : "mobile-view").classList.remove("hidden");

const socket = new UbiquitousSocket(onServerMessage, role);
const context = new ContextSensor((bw) => socket.send({ action: "set_context", bandwidth: bw }));

document.getElementById("btn-bandwidth").onclick = () => {
  const bw = context.toggleBandwidth();
  document.getElementById("btn-bandwidth").textContent = bw === "high" ? "Rede: Alta Banda" : "Rede: Baixa Banda";
};

if (role === "projector") {
  fetch("/api/cooltown-beacon")
    .then((r) => r.json())
    .then((data) => {
      document.getElementById("beacon-url").textContent = data.join_url;
      document.getElementById("qr-code").src =
        `https://api.qrserver.com/v1/create-qr-code/?size=170x170&data=${encodeURIComponent(data.join_url)}`;
    });
} else {
  bindTupleControls(socket, deviceId);

  document.getElementById("btn-join").onclick = () => {
    const name = document.getElementById("node-name").value.trim() || "Mobile";
    socket.send({ action: "register", device_id: deviceId, name, role: "mobile", bandwidth: context.bandwidth });
    socket.startLeaseRenewal(deviceId, name, "mobile", () => document.getElementById("chk-lease").checked);
    document.getElementById("security-card").classList.remove("hidden");
  };

  document.getElementById("btn-ask-pin").onclick = () => {
    socket.send({ action: "request_pin", device_id: deviceId });
    document.getElementById("pin-form").classList.remove("hidden");
  };

  document.getElementById("btn-confirm-pin").onclick = () => {
    const pin = document.getElementById("pin-input").value;
    socket.send({ action: "confirm_pin", device_id: deviceId, pin });
  };
}

function onServerMessage(msg) {
  if (msg.type === "pair_result") {
    if (msg.ok) {
      isPaired = true;
      document.getElementById("security-card").classList.add("hidden");
      document.getElementById("squirt-card").classList.remove("hidden");
    } else {
      alert("PIN inválido! Olhe o código exibido na tela do projetor.");
    }
  } else if (msg.type === "ephemeral_event" && role === "projector") {
    const log = document.getElementById("event-log");
    const line = document.createElement("div");
    line.textContent = `[${new Date().toLocaleTimeString()}] ${msg.summary}`;
    log.prepend(line);
  } else if (msg.type === "state_sync") {
    role === "projector" ? updateProjector(msg.payload) : updateMobile(msg.payload);
  }
}

function updateProjector(state) {
  const devList = document.getElementById("active-devices");
  if (state.mode === "low-bandwidth") {
    devList.innerHTML = `<li>Modo economia: ${state.active_devices_count} nós ativos</li>`;
  } else {
    devList.innerHTML = (state.devices || [])
      .map((d) => `<li><strong>${d.name}</strong> (${d.paired ? "Pareado" : "Visitante"}) — Lease: ${d.ttl}s</li>`)
      .join("") || "<li>Nenhum dispositivo ativo</li>";

    const pins = Object.entries(state.pending_pins || {});
    document.getElementById("pins-container").innerHTML = pins.length
      ? pins.map(([id, pin]) => `<div>Nó <code>${id}</code>: <span class="pin-badge">${pin}</span></div>`).join("")
      : "Nenhum dispositivo aguardando PIN.";
  }

  const container = document.getElementById("projector-tuples");
  container.innerHTML = "";
  (state.tuples || []).forEach((t) => container.appendChild(renderTupleCard(t, false)));
}

function updateMobile(state) {
  const container = document.getElementById("mobile-tuples");
  container.innerHTML = "";
  (state.tuples || []).forEach((t) => {
    container.appendChild(
      renderTupleCard(t, isPaired, (id) => socket.send({ action: "tuple_in", device_id: deviceId, tuple_id: id }))
    );
  });
}