export function bindTupleControls(socket, deviceId) {
  document.getElementById("btn-out").onclick = () => {
    const kind = document.getElementById("tuple-kind").value;
    const contentInput = document.getElementById("tuple-content");
    const content = contentInput.value.trim();
    if (!content) return;

    socket.send({ action: "tuple_out", device_id: deviceId, kind, content });
    contentInput.value = "";
  };
}

export function renderTupleCard(t, allowTake, onTake) {
  const isUrl = t.kind === "squirt_url";
  const badge = isUrl ? "eSQUIRT URL" : "NOTA";
  const body = isUrl && t.content.startsWith("http")
    ? `<a href="${t.content}" target="_blank" style="color:#c084fc">${t.content}</a>`
    : `<span>${t.content}</span>`;
  const meta = t.author ? `<small style="display:block;color:#94a3b8;margin-top:4px">Por ${t.author} às ${t.timestamp}</small>` : "";
  const btn = allowTake ? `<button class="take-btn" data-id="${t.id}">Consumir Tupla (IN)</button>` : "";

  const div = document.createElement("div");
  div.className = `tuple-item ${t.kind}`;
  div.innerHTML = `<strong>[${badge} #${t.id}]</strong><div>${body}</div>${meta}${btn}`;

  if (allowTake) {
    div.querySelector(".take-btn").onclick = () => onTake(t.id);
  }
  return div;
}