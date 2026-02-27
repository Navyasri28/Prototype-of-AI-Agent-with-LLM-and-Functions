"""
FastAPI Server – exposes the AI Agent via HTTP endpoints and serves the
web UI.

Endpoints
---------
POST /api/chat   – Send a message, get the agent's response + tool trace
GET  /api/tools  – List available tools
POST /api/reset  – Reset the conversation
"""

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from agent.core import AgentSession

app = FastAPI(title="AI Agent Prototype", version="1.0.0")

# Global agent session
session = AgentSession()

# Serve static files
STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------
@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")


# --------------------------------------------------------------------------
# API
# --------------------------------------------------------------------------
@app.post("/api/chat")
async def chat(request: Request):
    """Process a user message through the agent."""
    body = await request.json()
    message = body.get("message", "").strip()
    if not message:
        return JSONResponse({"error": "Message is required"}, status_code=400)

    try:
        result = session.run(message)
        return JSONResponse({
            "response": result["response"],
            "tool_calls": result["tool_calls"],
        })
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)


@app.get("/api/tools")
async def list_tools():
    """List all available tools."""
    from tools.registry import registry
    tools = registry.list_declarations()
    return JSONResponse({
        "tools": [
            {
                "name": t["name"],
                "description": t["description"],
                "parameters": t.get("parameters", {}),
            }
            for t in tools
        ]
    })


@app.post("/api/reset")
async def reset():
    """Reset the agent's conversation history."""
    session.reset()
    return JSONResponse({"status": "ok", "message": "Conversation reset"})


# --------------------------------------------------------------------------
# Run
# --------------------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
