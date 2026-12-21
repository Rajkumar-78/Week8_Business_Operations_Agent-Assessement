from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from pathlib import Path
from .db import init_db, connect
from .agent import run_agent, resolve_pending

app = FastAPI(title="Week 8 Business Operations Agent")

@app.on_event("startup")
def startup():
    init_db()

class RunRequest(BaseModel):
    goal: str
    user_id: str = "demo"
    force_runaway: bool = False

@app.get("/", response_class=HTMLResponse)
def home():
    return (Path(__file__).resolve().parent.parent / "ui" / "index.html").read_text(encoding="utf-8")

@app.post("/runs")
def start_run(request: RunRequest):
    result = run_agent(request.goal, request.user_id, request.force_runaway)
    if result["status"] == "RATE_LIMITED":
        raise HTTPException(status_code=429, detail=result["answer"])
    return result

@app.get("/pending-actions")
def pending_actions():
    with connect() as con:
        rows = con.execute("SELECT * FROM pending_actions ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]

@app.post("/pending-actions/{action_id}/approve")
def approve(action_id: int):
    result = resolve_pending(action_id, True)
    if result is None: raise HTTPException(status_code=404, detail="Action not found")
    return result

@app.post("/pending-actions/{action_id}/reject")
def reject(action_id: int):
    result = resolve_pending(action_id, False)
    if result is None: raise HTTPException(status_code=404, detail="Action not found")
    return result

@app.get("/runs/{run_id}")
def get_run(run_id: str):
    with connect() as con:
        rows = con.execute("SELECT * FROM agent_steps WHERE run_id=? ORDER BY step", (run_id,)).fetchall()
    if not rows: raise HTTPException(status_code=404, detail="Run not found")
    return [dict(r) for r in rows]

@app.get("/usage")
def usage():
    with connect() as con:
        rows = con.execute("SELECT user_id,run_id,tokens,created_at FROM usage ORDER BY id DESC LIMIT 50").fetchall()
    return [dict(r) for r in rows]
