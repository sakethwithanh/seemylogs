"""FastAPI app serving the log-viewer UI and JSON API."""
from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from .parser import parse_file, _match

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

# Trust the OS certificate store so HTTPS works behind corporate MITM proxies
# (self-signed root CA). Done once, globally; httpx then verifies normally.
try:
    import truststore

    truststore.inject_into_ssl()
except Exception:
    pass

STATIC_DIR = Path(__file__).parent / "static"

# log directory injected by the CLI before the server starts
LOG_DIR = Path(os.environ.get("LOGVIEW_DIR", ".")).resolve()

app = FastAPI(title="log-viewer")


def _log_files() -> list[dict]:
    if not LOG_DIR.is_dir():
        return []
    files = []
    for p in sorted(LOG_DIR.glob("*.log")) + sorted(LOG_DIR.glob("*.txt")):
        st = p.stat()
        files.append(
            {"name": p.name, "size": st.st_size, "mtime": int(st.st_mtime)}
        )
    files.sort(key=lambda f: f["mtime"], reverse=True)
    return files


def _safe_path(name: str) -> Path:
    # prevent path traversal; only files directly in LOG_DIR
    p = (LOG_DIR / name).resolve()
    if p.parent != LOG_DIR or not p.is_file():
        raise HTTPException(status_code=404, detail="file not found")
    return p


@app.get("/api/files")
def api_files():
    return {"dir": str(LOG_DIR), "files": _log_files()}


@app.get("/api/file/{name}")
def api_file(name: str):
    path = _safe_path(name)
    data = parse_file(str(path))
    data["name"] = name
    return JSONResponse(data)


@app.get("/api/tail/{name}")
async def api_tail(name: str, request: Request):
    """Server-Sent Events stream: pushes new lines as the file grows.

    Client already loaded the full file via /api/file; this starts at the
    current end-of-file and emits only lines appended after that.
    """
    path = _safe_path(name)

    async def gen():
        # seed: count lines already present so line numbers stay in sync
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            sent = len(f.read().splitlines())
        yield ": connected\n\n"
        while True:
            if await request.is_disconnected():
                break
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    lines = f.read().splitlines()
            except FileNotFoundError:
                break
            if len(lines) > sent:
                for i in range(sent, len(lines)):
                    line = lines[i]
                    parsed = _match(line)
                    if parsed:
                        payload = {
                            "type": "line",
                            "entry": {
                                "line_no": i + 1,
                                "timestamp": parsed["timestamp"],
                                "level": parsed["level"],
                                "logger": parsed["logger"],
                                "message": parsed["message"],
                                "raw": line,
                            },
                        }
                    else:
                        payload = {"type": "cont", "text": line}
                    yield f"data: {json.dumps(payload)}\n\n"
                sent = len(lines)
            else:
                yield ": ping\n\n"  # heartbeat keeps proxies from closing
            await asyncio.sleep(1.0)

    return StreamingResponse(
        gen(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/api/ask")
async def api_ask(payload: dict = Body(...)):
    """Proxy a chat request to Groq and stream the text deltas back.

    The API key travels only from this local server to Groq — the browser
    talks to localhost, not to Groq directly (no CORS, key stays on-machine).
    """
    import httpx

    api_key = (payload.get("api_key") or "").strip()
    model = payload.get("model") or "llama-3.3-70b-versatile"
    messages = payload.get("messages") or []
    if not api_key:
        raise HTTPException(status_code=400, detail="missing api_key")

    async def gen():
        body = {"model": model, "messages": messages, "stream": True, "temperature": 0.3}
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        try:
            async with httpx.AsyncClient(timeout=120) as client:
                async with client.stream("POST", GROQ_URL, json=body, headers=headers) as resp:
                    if resp.status_code != 200:
                        detail = (await resp.aread()).decode("utf-8", "replace")
                        yield f'data: {json.dumps({"error": f"Groq {resp.status_code}: {detail[:300]}"})}\n\n'
                        return
                    async for line in resp.aiter_lines():
                        if not line.startswith("data:"):
                            continue
                        data = line[5:].strip()
                        if data == "[DONE]":
                            break
                        try:
                            delta = json.loads(data)["choices"][0]["delta"].get("content")
                        except Exception:
                            delta = None
                        if delta:
                            yield f"data: {json.dumps({'delta': delta})}\n\n"
        except Exception as e:  # network / import errors
            yield f'data: {json.dumps({"error": str(e)})}\n\n'
        yield "data: [DONE]\n\n"

    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
