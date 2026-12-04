"use client";

import { useCallback, useEffect, useRef, useState } from "react";

type Page<T> = { items: T[]; next_cursor: string | null };
type ReadPage<T> = (query: { cursor?: string; limit: number }, signal: AbortSignal) => Promise<Page<T>>;

export function useClassroomPages<T>(read: ReadPage<T>) {
  const [items, setItems] = useState<T[]>([]);
  const [cursor, setCursor] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [problem, setProblem] = useState<{ error: unknown; more: boolean } | null>(null);
  const active = useRef<AbortController | null>(null);

  const load = useCallback(async (next: string | null) => {
    if (active.current) return;
    const controller = new AbortController();
    active.current = controller;
    setLoading(true);
    setProblem(null);
    try {
      const page = await read({ limit: 20, cursor: next ?? undefined }, controller.signal);
      if (controller.signal.aborted) return;
      setItems((previous) => next ? [...previous, ...page.items] : page.items);
      setCursor(page.next_cursor);
    } catch (error) {
      if (!controller.signal.aborted) setProblem({ error, more: Boolean(next) });
    } finally {
      if (active.current === controller) {
        active.current = null;
        setLoading(false);
      }
    }
  }, [read]);

  function reset(reload: boolean) {
    active.current?.abort();
    active.current = null;
    setItems([]);
    setCursor(null);
    setProblem(null);
    setLoading(false);
    if (reload) void load(null);
  }

  useEffect(() => {
    let disposed = false;
    queueMicrotask(() => { if (!disposed) void load(null); });
    return () => {
      disposed = true;
      active.current?.abort();
      active.current = null;
    };
  }, [load]);

  return { items, cursor, loading, problem, reset, load };
}