"use client";

import { clearBoard, undoBoard, triggerAction } from "@/lib/api";

export default function ActionsBar() {
  async function onClear() {
    await clearBoard();
  }

  async function onUndo() {
    await undoBoard();
  }

  async function onTrigger() {
    await triggerAction();
  }

  return (
    <footer className="border-t border-slate-800 px-6 py-3">
      <div className="flex items-center gap-3 flex-wrap">

        <button onClick={onClear}
          className="px-3 py-1.5 text-sm rounded-md border border-slate-700 hover:bg-slate-800 transition">
          Clear Board
        </button>

        <button onClick={onUndo}
          className="px-3 py-1.5 text-sm rounded-md border border-slate-700 hover:bg-slate-800 transition">
          Undo
        </button>

        <button onClick={onTrigger}
          className="px-3 py-1.5 text-sm rounded-md border border-slate-700 hover:bg-slate-800 transition">
          Trigger Action
        </button>

        <button className="ml-auto px-3 py-1.5 text-sm rounded-md border border-slate-700 hover:bg-slate-800 transition">
          Settings
        </button>

      </div>
    </footer>
  );
}
