"use client";

import { useEffect, useState } from "react";
import { getGeneratedOutput } from "@/lib/api";

export default function OutputPanel() {
  const [output, setOutput] = useState("No output yet");
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const res = await getGeneratedOutput(); // { output: "..." }
        setOutput(res?.output || "No output yet");
        setError("");
      } catch (e) {
        setError("Backend offline");
      }
    }

    load();
    const interval = setInterval(load, 1000); // poll every 1s

    return () => clearInterval(interval);
  }, []);

  return (
    <section className="bg-slate-900/50 border border-slate-800 rounded-xl p-4">
      <h2 className="text-lg font-medium mb-3">Generated Output</h2>

      {error && <p className="text-red-400 text-sm mb-2">{error}</p>}

      <div className="min-h-20 text-slate-300 text-sm whitespace-pre-wrap">
        {output}
      </div>
    </section>
  );
}
