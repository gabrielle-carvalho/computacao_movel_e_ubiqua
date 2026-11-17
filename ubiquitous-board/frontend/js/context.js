export function detectRole() {
  const params = new URLSearchParams(window.location.search);
  if (params.get("role") === "mobile") return "mobile";
  return window.innerWidth < 768 ? "mobile" : "projector";
}

export class ContextSensor {
  constructor(onBandwidthChange) {
    this.bandwidth = "high";
    this.onBandwidthChange = onBandwidthChange;
  }

  toggleBandwidth() {
    this.bandwidth = this.bandwidth === "high" ? "low" : "high";
    document.body.classList.toggle("low-bandwidth", this.bandwidth === "low");
    this.onBandwidthChange(this.bandwidth);
    return this.bandwidth;
  }
}