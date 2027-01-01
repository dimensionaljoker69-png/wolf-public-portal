window.WolfBay = {
  savePacket(bayKey, packet) {
    const key = "wolf_packets_" + bayKey;
    const list = JSON.parse(localStorage.getItem(key) || "[]");
    packet.rev = list.length + 1;
    list.unshift(packet);
    localStorage.setItem(key, JSON.stringify(list.slice(0, 25)));
    return list;
  },
  loadPackets(bayKey) {
    return JSON.parse(localStorage.getItem("wolf_packets_" + bayKey) || "[]");
  },
  formatClientBrief(p) {
    return [
      `BAY: ${p.bay} (Rev ${p.rev})`,
      `CLIENT: ${p.client}`,
      `SCOPE: ${p.scope}`,
      `ESTIMATE / DEPOSIT: ${p.tier || "TBD"}`,
      `NEXT: Confirm changes -> lock deposit -> dispatch`
    ].join("\n");
  }
};
