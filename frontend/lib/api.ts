// src/lib/api.ts
export const API_BASE = "http://127.0.0.1:8000";

// Health
export async function checkHealth() {
  try {
    const res = await fetch(`${API_BASE}/health`, {
      cache: "no-store",
    });
    return await res.json();
  } catch {
    return { status: "offline" };
  }
}

// Generated output
export async function getGeneratedOutput() {
  const res = await fetch(`${API_BASE}/generated_output`, {
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to fetch generated_output");
  return await res.json(); // { output: "..." }
}

// Gesture status
export async function getGestureStatus() {
  const res = await fetch(`${API_BASE}/gesture/status`, {
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to fetch gesture_status");
  return await res.json(); // { gesture, x, y }
}

// Board controls
export async function clearBoard() {
  const res = await fetch(`${API_BASE}/board/clear`, { method: "POST" });
  return await res.json();
}

export async function undoBoard() {
  const res = await fetch(`${API_BASE}/board/undo`, { method: "POST" });
  return await res.json();
}

export async function triggerAction() {
  const res = await fetch(`${API_BASE}/action/trigger`, { method: "POST" });
  return await res.json();
}
