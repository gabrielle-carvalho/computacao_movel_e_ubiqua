export class UbiquitousSocket {
  constructor(onMessage, role) {
    const proto = window.location.protocol === "https:" ? "wss" : "ws";
    this.ws = new WebSocket(`${proto}://${window.location.host}/ws?role=${encodeURIComponent(role)}`);
    this.ws.onmessage = (ev) => onMessage(JSON.parse(ev.data));
    this.timer = null;
  }

  send(data) {
    if (this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    }
  }

  startLeaseRenewal(deviceId, name, role, shouldRenewFn) {
    if (this.timer) clearInterval(this.timer);
    this.timer = setInterval(() => {
      if (shouldRenewFn()) {
        this.send({ action: "heartbeat", device_id: deviceId, name, role });
      }
    }, 3000); // Renova a cada 3s dentro da janela de 10s
  }
}