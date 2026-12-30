"use client";

import { useEffect, useRef } from "react";
import type { components } from "@/types/api.generated";

type Scene = components["schemas"]["ReviewedVisual"];
type Block = Scene["steps"][number]["blocks"][number];

type Point = readonly [number, number];

function project(points: readonly Point[]) {
  const xs = points.map(([x]) => x);
  const ys = points.map(([, y]) => y);
  const minX = Math.min(...xs), minY = Math.min(...ys);
  const width = Math.max(...xs) - minX;
  const height = Math.max(...ys) - minY;
  const scale = 78 / Math.max(width, height, 1);
  return ([x, y]: Point): Point => [
    50 + (x - minX - width / 2) * scale,
    50 - (y - minY - height / 2) * scale,
  ];
}

function GraphReplay({ points }: { points: readonly number[][] }) {
  const line = useRef<SVGPolylineElement>(null);

  useEffect(() => {
    const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
    function cancelIfReduced() {
      if (preference.matches) line.current?.getAnimations().forEach((animation) => animation.cancel());
    }
    preference.addEventListener("change", cancelIfReduced);
    return () => preference.removeEventListener("change", cancelIfReduced);
  }, []);

  return <>
    <svg className="w-full max-w-md text-primary" viewBox="0 0 100 100" aria-hidden="true">
      <path d="M 12 8 V 88 H 92" fill="none" stroke="currentColor" strokeWidth=".5" />
      <polyline ref={line} points={points.map((point) => point.join(",")).join(" ")}
        pathLength="1" fill="none" stroke="currentColor" strokeWidth="1.5" />
      {points.map(([x, y]) => <circle key={x} cx={x} cy={y} r="1.5" fill="currentColor" />)}
    </svg>
    <section className="justify-self-start motion-reduce:hidden">
      <button className="control" onClick={() => {
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches || !line.current) return;
      for (const animation of line.current.getAnimations()) animation.cancel();
      line.current.animate([
        { strokeDasharray: "1 1", strokeDashoffset: "1" },
        { strokeDasharray: "1 1", strokeDashoffset: "0" },
      ], { duration: 900, easing: "linear" });
      }}>Trace graph</button>
    </section>
  </>;
}

export function SceneBlock({ block }: { block: Block }) {
  switch (block.kind) {
    case "text": return <p>{block.text}</p>;
    case "equation": return <section className="grid gap-2">
      <p className="text-2xl font-semibold">{block.expression}</p>
      <p>{block.explanation}</p>
    </section>;
    case "graph": {
      const xs = block.points.map(([x]) => x);
      const ys = block.points.map(([, y]) => y);
      const minX = Math.min(...xs);
      const minY = Math.min(...ys);
      const width = Math.max(...xs) - minX;
      const height = Math.max(...ys) - minY || 1;
      const points = block.points.map(([x, y]) => {
        const position = 12 + 76 * (x - minX) / width;
        return [position, 88 - 76 * (y - minY) / height];
      });
      return <figure className="grid gap-3">
        <figcaption>{block.vertical} versus {block.horizontal}</figcaption>
        <GraphReplay points={points} />
        <table className="w-full max-w-md text-left">
          <thead><tr><th scope="col">{block.horizontal}</th><th scope="col">{block.vertical}</th></tr></thead>
          <tbody>{block.points.map(([x, y]) => <tr key={x}><td>{x}</td><td>{y}</td></tr>)}</tbody>
        </table>
      </figure>;
    }
    case "flowchart": return <ol className="grid gap-2 list-decimal pl-5">
      {block.steps.map((item, index) => <li key={index}>{item}</li>)}
    </ol>;
    case "timeline": return <ol className="grid gap-2">
      {block.entries.map((item, index) => <li key={index}><strong>{item.when}</strong> {item.event}</li>)}
    </ol>;
    case "circuit": {
      const total = block.components.length;
      const symbols = {
        battery: "M 0 -6 V 6 M 4 -4 V 4",
        resistor: "M -6 0 L -4 -3 L -2 3 L 0 -3 L 2 3 L 4 -3 L 6 0",
        lamp: "M -4 0 A 4 4 0 1 1 4 0 A 4 4 0 1 1 -4 0 M -3 -3 L 3 3 M -3 3 L 3 -3",
        "switch-open": "M -5 0 L 4 -4",
        "switch-closed": "M -5 0 H 5",
      };
      const width = total * 24 + 12;
      return <figure className="grid gap-3">
        <figcaption>Circuit components in connection order</figcaption>
        <svg className="w-full max-w-md text-primary" viewBox={`0 0 ${width} 40`} aria-hidden="true">
          <path d={`M 12 12 H 8 V 32 H ${width - 8} V 12 H ${width - 12}`}
            fill="none" stroke="currentColor" />
          {block.components.map((item, index) => <g key={index} transform={`translate(${18 + 24 * index} 12)`}>
            <path d={symbols[item.symbol]} fill="none" stroke="currentColor" strokeWidth="1.3" />
            {index < total - 1 && <path d="M 6 0 H 18" stroke="currentColor" />}
          </g>)}
        </svg>
        <ol aria-label="Circuit components" className="flex list-decimal flex-wrap gap-x-8 gap-y-2 pl-5">
          {block.components.map((item, index) => <li key={index}>{item.label}</li>)}
        </ol>
      </figure>;
    }
    case "physics": {
      const position = project(block.vectors.flatMap((item) => [item.start, item.end]));
      return <figure className="grid gap-3">
        <figcaption>Physics vectors</figcaption>
        <svg className="w-full max-w-md text-primary" viewBox="0 0 100 100" aria-hidden="true">
          {block.vectors.map((item, index) => {
            const [x, y] = position(item.start), [endX, endY] = position(item.end);
            const angle = Math.atan2(endY - y, endX - x);
            return <g key={index}>
              <path d={`M ${x} ${y} L ${endX} ${endY}`} fill="none" stroke="currentColor" />
              <path d={`M -5 -2 L 0 0 L -5 2`} fill="none" stroke="currentColor"
                transform={`translate(${endX} ${endY}) rotate(${angle * 180 / Math.PI})`} />
              <text x={(x + endX) / 2} y={(y + endY) / 2 - 3} fill="currentColor" fontSize="5">{index + 1}</text>
            </g>;
          })}
        </svg>
        <ol className="grid list-decimal gap-2 pl-5">
          {block.vectors.map((item, index) => <li key={index}>{item.label} from ({item.start.join(", ")}) to ({item.end.join(", ")})</li>)}
        </ol>
      </figure>;
    }
    case "geometry": {
      const position = project(block.vertices);
      return <figure className="grid gap-3">
        <figcaption>Geometry diagram</figcaption>
        <svg className="w-full max-w-md text-primary" viewBox="0 0 100 100" aria-hidden="true">
          <polygon points={block.vertices.map((point) => position(point).join(",")).join(" ")}
            fill="none" stroke="currentColor" />
          {block.vertices.map((point, index) => {
            const [x, y] = position(point);
            return <text key={index} x={x + 2} y={y - 2} fill="currentColor" fontSize="5">{index + 1}</text>;
          })}
        </svg>
        <ol aria-label="Geometry vertices" className="grid list-decimal gap-2 pl-5">
          {block.vertices.map((point, index) => <li key={index}>({point.join(", ")})</li>)}
        </ol>
      </figure>;
    }
  }
}
