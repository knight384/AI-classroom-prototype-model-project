// Notifications can invalidate local state only. No messages confer authorization.
const channel = "study-source-withdrawal";
export function withdrawn(id: string) {
  window.dispatchEvent(new CustomEvent(channel, { detail: id }));
  if (typeof BroadcastChannel === "undefined") return;
  const bus = new BroadcastChannel(channel);
  bus.postMessage(id);
  bus.close();
}

export function onWithdrawal(invalidate: (id: string) => void) {
  const handle = (event: Event) => invalidate((event as CustomEvent<string>).detail);
  window.addEventListener(channel, handle);
  const bus = typeof BroadcastChannel !== "undefined" ? new BroadcastChannel(channel) : null;
  if (bus) bus.onmessage = event => {
    if (typeof event.data === "string") invalidate(event.data);
  };
  return () => { window.removeEventListener(channel, handle); bus?.close(); };
}
