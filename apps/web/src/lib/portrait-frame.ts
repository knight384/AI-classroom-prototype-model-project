import type { Still } from "./portrait-policy";

// The host owns at most one decoded still and one candidate. No frame clock.
export function createFrame(host: HTMLElement) {
  let next: HTMLImageElement | undefined;
  let current: HTMLImageElement | undefined;
  function cancel() {
    next?.removeAttribute("src");
    next = undefined;
  }
  function dispose() {
    cancel();
    current?.removeAttribute("src");
    current = undefined;
    host.replaceChildren();
  }
  function show(asset: Still, fallback?: Still) {
    cancel();
    if (current?.getAttribute("src") === asset.path) return;
    const candidate = new Image(asset.width, asset.height);
    if (typeof candidate.decode !== "function") { dispose(); return; }
    next = candidate;
    candidate.alt = "";
    candidate.decoding = "async";
    candidate.className = "guide-still";
    candidate.src = asset.path;
    void candidate.decode().then(() => {
      if (next !== candidate) return;
      if (candidate.naturalWidth !== asset.width || candidate.naturalHeight !== asset.height)
        throw new Error("Portrait dimensions changed");
      next = undefined;
      current = candidate;
      host.replaceChildren(candidate);
    }).catch(() => {
      if (next !== candidate) return;
      if (fallback && fallback !== asset) show(fallback);
      else dispose();
    });
  }
  return {show, cancel, dispose};
}
