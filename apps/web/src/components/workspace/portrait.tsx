"use client";

import { createContext, useContext, useLayoutEffect, useRef } from "react";
import pack from "@/lib/portrait-pack.json";
import { createFrame } from "@/lib/portrait-frame";
import { resolveStill, type Expression, type GuideKey, type Still } from "@/lib/portrait-policy";

export const PortraitMode = createContext({textOnly:false, toggle: () => {}});
export const hasPortraits = pack.assets.length > 0;
const withdrawn = new Set<string>();
const invalidate = "classroom:portrait-withdrawal";

// Denial only. A replacement requires a newly reviewed build.
export function withdrawPortraits(collection: string, version: string) {
  if (!(pack.assets as Still[]).some(a => a.collection === collection && a.version === version)) return;
  withdrawn.add(collection + "/" + version);
  window.dispatchEvent(new Event(invalidate));
}

export function Portrait({item, expression = "neutral", preview = false}: {
  item: GuideKey; expression?: Expression; preview?: boolean;
}) {
  const {textOnly} = useContext(PortraitMode);
  if (textOnly || !hasPortraits) return null;
  return <Frame key={item.collection + "/" + item.id} item={item} expression={expression} size={preview ? 96 : 40} />;
}

function Frame({item, expression, size}: {item: GuideKey; expression: Expression; size: number}) {
  const host = useRef<HTMLSpanElement>(null);
  const frame = useRef<ReturnType<typeof createFrame> | null>(null);
  useLayoutEffect(() => {
    const renderer = createFrame(host.current!);
    frame.current = renderer;
    return () => { renderer.dispose(); frame.current = null; };
  }, []);
  useLayoutEffect(() => {
    const renderer = frame.current!;
    const node = host.current!;
    let visible = false;
    let timer: number | undefined;
    let stopped = false;
    function hide() {
      renderer.dispose();
      node.removeAttribute("title");
    }
    function update() {
      if (stopped) return;
      window.clearTimeout(timer);
      const now = Date.now();
      const image = resolveStill(pack.assets, item, expression, now);
      const base = resolveStill(pack.assets, item, "neutral", now);
      if (!visible || document.hidden || !image || !base || withdrawn.has(item.collection + "/" + image.version)) {
        hide();
        return;
      }
      node.title = image.credit;
      renderer.show(image, base);
      timer = window.setTimeout(update, Math.min(image.expires - now, base.expires - now, 2147483647));
    }
    const observer = typeof IntersectionObserver === "undefined" ? null :
      new IntersectionObserver(entries => {
        visible = entries.some(entry => entry.isIntersecting);
        update();
      });
    if (!observer) hide();
    observer?.observe(node);
    window.addEventListener(invalidate, update);
    window.addEventListener("pagehide", hide);
    window.addEventListener("pageshow", update);
    document.addEventListener("visibilitychange", update);
    return () => {
      stopped = true;
      renderer.cancel();
      observer?.disconnect();
      window.clearTimeout(timer);
      window.removeEventListener(invalidate, update);
      window.removeEventListener("pagehide", hide);
      window.removeEventListener("pageshow", update);
      document.removeEventListener("visibilitychange", update);
    };
  }, [item, expression]);
  return <span aria-hidden="true" ref={host} className="block shrink-0 overflow-hidden rounded-xl bg-background"
    style={{ width:size, height:size }} />;
}
