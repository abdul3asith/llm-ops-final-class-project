"use client";

import { useEffect, useState } from "react";
import { checkHealth, getGestureStatus } from "@/lib/api";

export default function GestureStatus() {
  const [status, setStatus] = useState("Checking...");
  const [gesture, setGesture] = useState("—");
  const [coords, setCoords] = useState("(x, y)");

  useEffect(() => {
    async function load() {
      try {
        const health = await checkHealth();
        setStatus(health?.status ?? "offline");

        const g = await getGestureStatus();
        setGesture(g?.gesture ?? "—");
        const x = g?.x ?? "-";
        const y = g?.y ?? "-";
        setCoords(`(${x}, ${y})`);
      } catch {
        setStatus("offline");
      }
    }

    load();
    const interval = setInterval(load, 500);
    return () => clearInterval(interval);
  }, []);

  return (
    <section className="bg-slate-900/50 border border-slate-800 rounded-xl p-4">
      <h2 className="text-lg font-medium mb-3">Gesture Status</h2>

      <div className="space-y-2 text-sm">
        <p>Backend: <span className="text-slate-400">{status}</span></p>
        <p>Gesture: <span className="text-slate-400">{gesture}</span></p>
        <p>Coordinates: <span className="text-slate-400">{coords}</span></p>
      </div>
    </section>
  );
}
