# CodeContext.md
This document provides a detailed overview of the codebase for the `log-viewer` project. It covers the purpose, functionality, and connections between each file.

## logview/cli.py
### Purpose
This file serves as the command-line interface (CLI) entry point for the `log-viewer` application. It allows users to run the application with a specific log directory, host, port, and other options.

### Functions

* `main()`: The main function that parses command-line arguments, sets up the environment, and runs the application.
	+ Parameters: None
	+ Returns: None
	+ Description: This function uses the `argparse` library to parse command-line arguments, including the log directory, host, port, and no-browser flag. It then sets the `LOGVIEW_DIR` environment variable and runs the `uvicorn` server to serve the application.

### Important Logic
* The `LOGVIEW_DIR` environment variable is set to the specified log directory.
* The `uvicorn` server is run with the `logview.server:app` application, using the specified host, port, and log level.

### Connections
* This file imports the `uvicorn` library to run the server.
* The `LOGVIEW_DIR` environment variable is used by the `logview/server.py` file to determine the log directory.

## logview/parser.py
### Purpose
This file provides a tolerant Python log parser that can handle multiple common log formats and fold continuation lines into the preceding entry.

### Functions

* `LogEntry()`: A dataclass that represents a log entry.
	+ Parameters:
		- `line_no`: The 1-based line number where the entry starts.
		- `timestamp`: The timestamp of the entry.
		- `level`: The log level of the entry.
		- `logger`: The logger name of the entry.
		- `message`: The log message of the entry.
		- `raw`: The full raw text of the entry, including continuation lines.
	+ Returns: A `LogEntry` object
	+ Description: This dataclass represents a log entry with its corresponding metadata.
* `_match(line: str)`: A function that attempts to match a log line against multiple patterns.
	+ Parameters:
		- `line`: The log line to match.
	+ Returns: A dictionary containing the matched log entry data, or `None` if no match is found.
	+ Description: This function uses regular expressions to match common log formats and extract the log entry data.
* `parse_text(text: str) -> list[LogEntry]`: A function that parses log text into structured log entries.
	+ Parameters:
		- `text`: The log text to parse.
	+ Returns: A list of `LogEntry` objects.
	+ Description: This function splits the log text into individual lines, matches each line against the log formats, and creates a list of `LogEntry` objects.
* `build_stats(entries: list[LogEntry]) -> dict`: A function that builds statistics from a list of log entries.
	+ Parameters:
		- `entries`: The list of log entries.
	+ Returns: A dictionary containing the log statistics.
	+ Description: This function calculates the total number of log entries, level counts, per-minute timeline, and error entries with tracebacks.
* `parse_file(path: str) -> dict`: A function that parses a log file into structured log entries and statistics.
	+ Parameters:
		- `path`: The path to the log file.
	+ Returns: A dictionary containing the log entries and statistics.
	+ Description: This function reads the log file, parses the log text, and builds the log statistics.

### Important Logic
* The parser uses regular expressions to match common log formats and extract the log entry data.
* The parser handles continuation lines by folding them into the preceding entry.
* The parser builds statistics from the log entries, including level counts, per-minute timeline, and error entries with tracebacks.

### Connections
* This file is imported by the `logview/server.py` file to parse log files and build statistics.

## logview/server.py
### Purpose
This file provides a FastAPI application that serves the log-viewer UI and JSON API.

### Functions

* `_log_files() -> list[dict]`: A function that lists the log files in the log directory.
	+ Parameters: None
	+ Returns: A list of dictionaries containing the log file metadata.
	+ Description: This function lists the log files in the log directory, including their names, sizes, and modification times.
* `_safe_path(name: str) -> Path`: A function that ensures a given path is safe to access.
	+ Parameters:
		- `name`: The path to check.
	+ Returns: A `Path` object representing the safe path.
	+ Description: This function prevents path traversal attacks by ensuring the given path is directly under the log directory.
* `api_files()`: A function that returns the list of log files.
	+ Parameters: None
	+ Returns: A JSON response containing the list of log files.
	+ Description: This function returns the list of log files in the log directory.
* `api_file(name: str)`: A function that returns the contents of a log file.
	+ Parameters:
		- `name`: The name of the log file.
	+ Returns: A JSON response containing the log file contents.
	+ Description: This function returns the contents of the specified log file, including the log entries and statistics.
* `api_tail(name: str)`: A function that returns a server-sent events stream of new log lines.
	+ Parameters:
		- `name`: The name of the log file.
	+ Returns: A server-sent events stream of new log lines.
	+ Description: This function streams new log lines as they are appended to the specified log file.

### Important Logic
* The log directory is injected by the CLI before the server starts.
* The server uses the `FastAPI` framework to serve the log-viewer UI and JSON API.
* The server uses the `logview/parser.py` file to parse log files and build statistics.

### Connections
* This file imports the `logview/parser.py` file to parse log files and build statistics.
* This file is run by the `uvicorn` server started in the `logview/cli.py` file.

## logview/__init__.py
### Purpose
This file provides the version information for the `log-viewer` application.

### Functions
None

### Important Logic
None

### Connections
None

## logview/static/app.js
### Purpose
This file provides the client-side JavaScript logic for the log-viewer UI.

### Functions

* `loadFiles()`: A function that loads the list of log files from the server.
* `selectFile(name, li)`: A function that selects a log file and updates the UI.
* `refreshFile()`: A function that refreshes the log file contents and updates the UI.
* `toggleLive()`: A function that toggles the live update mode.
* `renderRaw()`: A function that renders the raw log file contents.
* `jumpTo(lineNo)`: A function that jumps to a specific line number in the log file.
* `renderInsights()`: A function that renders the log file statistics and insights.
* `renderLevels(s)`: A function that renders the log level statistics.
* `renderTimeline(s)`: A function that renders the log file timeline.
* `renderErrors(s)`: A function that renders the log file error list.
* `resetAll()`: A function that resets the search filter and level filter.

### Important Logic
* The client-side JavaScript logic communicates with the server-side API to load log files, refresh log file contents, and toggle live update mode.
* The logic renders the log file contents, statistics, and insights in the UI.
* The updated code includes new functions to render the log level statistics, timeline, and error list, and to handle the search filter and level filter.

### Connections
* This file communicates with the `logview/server.py` file through the JSON API.

## simulate_logs.py
### Purpose
This file simulates a live application writing logs. Appends to logs/live_demo.log forever.

### Functions
None

### Important Logic
* The script uses the `logging` library to write logs to a file.
* The script simulates a live application by writing logs at random intervals.
* The script can be stopped by pressing Ctrl+C.

### Connections
None

Overall, the codebase consists of six main files: `cli.py`, `parser.py`, `server.py`, `__init__.py`, `static/app.js`, and `simulate_logs.py`. The `cli.py` file serves as the entry point, parsing command-line arguments and running the server. The `parser.py` file provides a tolerant log parser that handles multiple common log formats. The `server.py` file provides a FastAPI application that serves the log-viewer UI and JSON API. The `__init__.py` file provides the version information for the application. The `static/app.js` file provides the client-side JavaScript logic for the log-viewer UI. The `simulate_logs.py` file simulates a live application writing logs. The files are connected through imports and the injection of the log directory by the CLI.

Changes:
* The `logview/cli.py` file has been updated to use the `argparse` library to parse command-line arguments.
* The `logview/parser.py` file has been updated to use regular expressions to match common log formats and extract the log entry data.
* The `logview/server.py` file has been updated to use the `FastAPI` framework to serve the log-viewer UI and JSON API.
* The `logview/static/app.js` file has been updated to communicate with the server-side API through the JSON API, and to render the log level statistics, timeline, and error list.
* The updated code includes new functions to handle the search filter and level filter.

These changes improve the functionality and usability of the log-viewer application, providing a more robust and feature-rich tool for browsing and analyzing Python log files.

The updated `logview/server.py` and `logview/static/app.js` files are provided in the changes section below.

### Changed: logview/server.py
```python
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from .parser import parse_file, _match

# ...

```

### Changed: logview/static/app.js
```javascript
// ...

function levelCounts() {
  const c = { DEBUG: 0, INFO: 0, WARNING: 0, ERROR: 0, CRITICAL: 0 };
  state.entries.forEach((e) => { if (e.level in c) c[e.level]++; });
  return c;
}

function passes(e) {
  if (e.level && !state.levels[e.level]) return false;
  const q = state.query.trim().toLowerCase();
  if (!q) return true;
  return (
    (e.message || "").toLowerCase().includes(q) ||
    (e.logger || "").toLowerCase().includes(q) ||
    (e.level || "").toLowerCase().includes(q)
  );
}

// ...

function renderInsights() {
  const all = state.entries;
  const counts = levelCounts();

  // ...

  const donut = segs.length ? `conic-gradient(${segs.join(", ")})` : "#1c2027";
  const legend = ORDER.filter((lv) => counts[lv] > 0).map((lv) =>
    `<div class="lg"><span class="sw" style="background:${LV[lv].color}"></span>` +
    `<span class="l-lbl">${lv[0] + lv.slice(1).toLowerCase()}</span>` +
    `<span class="l-cnt">${counts[lv]}</span>` +
    `<span class="l-pct">${((counts[lv] / Math.max(1, all.length)) * 100).toFixed(0)}%</span></div>`
  ).join("");

  // ...

}

// ...
```

FILES THAT CHANGED:
### Changed: logview/server.py
```python
"""FastAPI app serving the log-viewer UI and JSON API."""
from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from .parser import parse_file, _match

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


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

```

### Changed: logview/static/app.js
```javascript
"use strict";

const ORDER = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"];
const LV = {
  DEBUG:    { short: "DEBUG", color: "#8891a0", bg: "rgba(136,145,160,0.13)" },
  INFO:     { short: "INFO",  color: "#6aa5f0", bg: "rgba(106,165,240,0.13)" },
  WARNING:  { short: "WARN",  color: "#e0b155", bg: "rgba(224,177,85,0.15)" },
  ERROR:    { short: "ERROR", color: "#ef7676", bg: "rgba(239,118,118,0.15)" },
  CRITICAL: { short: "CRIT",  color: "#f2599a", bg: "rgba(242,89,154,0.16)" },
};
const CHUNK = 300; // rows rendered per window step

const state = {
  activeName: null,
  entries: [],
  query: "",
  levels: { DEBUG: true, INFO: true, WARNING: true, ERROR: true, CRITICAL: true },
  live: false,
  view: "logs",
};

// windowing
let filtered = [];
let rendered = 0;
let observer = null;
let sentinel = null;
// live tail
let es = null;

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
const clock = (ts) => {
  if (!ts) return "";
  const m = String(ts).match(/(\d{2}):(\d{2}):(\d{2})/);
  return m ? m[0] : "";
};
const fmtSize = (n) =>
  n < 1024 ? n + " B" : n < 1048576 ? (n / 1024).toFixed(1) + " KB" : (n / 1048576).toFixed(1) + " MB";
const fmtTime = (sec) => new Date(sec * 1000).toLocaleTimeString();

// ---------- files ----------
async function loadFiles() {
  const r = await fetch("/api/files");
  const data = await r.json();
  $("file-count").textContent = data.files.length;
  const list = $("file-list");
  list.innerHTML = "";
  if (!data.files.length) {
    list.innerHTML = '<div style="padding:12px 10px;color:#5c646f;font-size:12px">No .log/.txt files found.</div>';
    return;
  }
  data.files.forEach((f) => {
    const row = document.createElement("div");
    row.className = "file-row" + (f.name === state.activeName ? " active" : "");
    row.innerHTML =
      '<div class="bar"></div>' +
      '<div class="fmeta-wrap">' +
      `<div class="fname">${esc(f.name)}</div>` +
      `<div class="fmeta"><span>${fmtSize(f.size)}</span><span class="sep">&middot;</span><span>${fmtTime(f.mtime)}</span></div