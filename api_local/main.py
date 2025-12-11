from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
import json
import os
from typing import Optional

from engine.openai_client import recognize_board_image, rewrite_or_answer
# from engine.tts_local import speak


# ------------------------------------------------------
# GLOBAL STATE
# ------------------------------------------------------
gesture_state = {"gesture": None, "x": None, "y": None}
board_state = {"output": ""}

LOG_PATH = "api_local/logs/run_log.json"
SNAPSHOT_DIR = "captures"
os.makedirs(SNAPSHOT_DIR, exist_ok=True)

app = FastAPI(title="VSB Local API")


# ------------------------------------------------------
# CORS – required for frontend to connect
# ------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # Allow all (for local dev)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------------------------------
# Helpers
# ------------------------------------------------------
def log_event(event_type: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    entry = {
        "timestamp": datetime.now().isoformat(),
        "event": event_type,
        "payload": payload,
    }
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


# ------------------------------------------------------
# MODELS
# ------------------------------------------------------
class GestureEvent(BaseModel):
    gesture: str
    x: int
    y: int
    state: Optional[str] = None


class SnapshotOpenAIResult(BaseModel):
    status: str
    recognized_text: Optional[str]
    llm_response: Optional[str]
    saved_as: str


# ------------------------------------------------------
# HEALTH CHECK
# ------------------------------------------------------
@app.get("/health")
def health_check():
    msg = {"status": "ok", "engine": "vsb_local_api"}
    log_event("health_check", msg)
    return msg


# ------------------------------------------------------
# GESTURE ENDPOINTS
# ------------------------------------------------------
@app.post("/gesture/event")
async def receive_gesture(event: GestureEvent):
    data = event.dict()
    gesture_state["gesture"] = data.get("gesture")
    gesture_state["x"] = data.get("x")
    gesture_state["y"] = data.get("y")

    log_event("gesture_event", data)
    print(f"[API] /gesture/event → {data}")
    return {"status": "received"}


@app.get("/gesture/status")
async def get_gesture_status():
    return gesture_state


# ------------------------------------------------------
# BOARD STATE ENDPOINTS
# ------------------------------------------------------
@app.get("/generated_output")
async def get_generated_output():
    return board_state


@app.post("/board/clear")
async def clear_board():
    board_state["output"] = ""
    return {"status": "cleared"}


@app.post("/board/undo")
async def undo_last():
    return {"status": "undo-not-implemented"}


@app.post("/action/trigger")
async def trigger_action():
    return {"status": "triggered"}


# ------------------------------------------------------
# SNAPSHOT + OPENAI PROCESSING
# ------------------------------------------------------
@app.post("/snapshot/openai", response_model=SnapshotOpenAIResult)
async def snapshot_openai(file: UploadFile = File(...)):
    """
    Receives board image, performs OCR via OpenAI vision,
    runs rewrite/QA logic, stores final output, and returns JSON.
    """

    # 1. Save uploaded image
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"{timestamp}_{file.filename or 'board.png'}"
    save_path = os.path.join(SNAPSHOT_DIR, filename)

    content = await file.read()
    with open(save_path, "wb") as f:
        f.write(content)

    print(f"[API] Saved snapshot → {save_path}")

    # 2. OCR step
    try:
        recognized_text = recognize_board_image(content)
        recognized_text = (recognized_text or "").strip()
    except Exception as e:
        return SnapshotOpenAIResult(
            status="error",
            recognized_text=None,
            llm_response=None,
            saved_as=save_path,
        )

    # 3. LLM rewrite/answer step
    llm_response = None
    if recognized_text:
        try:
            llm_response = rewrite_or_answer(recognized_text)
            llm_response = (llm_response or "").strip()
        except:  # noqa: E722
            llm_response = None

    # 4. Store final output for frontend
    final_text = llm_response or recognized_text or ""
    board_state["output"] = final_text

    # 5. Return result
    return SnapshotOpenAIResult(
        status="ok",
        recognized_text=recognized_text,
        llm_response=llm_response,
        saved_as=save_path,
    )


    # ---- LLM Step ----
    llm_response = None
    if recognized_text:
        try:
            llm_response = rewrite_or_answer(recognized_text)
            llm_response = (llm_response or "").strip()
            print(f"[OPENAI] LLM response: {llm_response!r}")
        except Exception as e:
            log_event("snapshot_error", {"step": "llm", "error": str(e)})

    # Store for frontend output panel
    board_state["output"] = llm_response or recognized_text or ""

    # Log event
    log_event("snapshot_openai", {
        "saved_as": save_path,
        "recognized_text": recognized_text,
        "llm_response": llm_response
    })

    # Return JSON
    return SnapshotOpenAIResult(
        status="ok",
        recognized_text=recognized_text,
        llm_response=llm_response,
        saved_as=save_path,
    )
