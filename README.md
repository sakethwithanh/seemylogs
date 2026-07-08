<h1 align="center">seemylogs</h1>

<p align="center">
  <b>Point it at a log folder and read the run's <i>story</i> in your browser.</b><br>
  Health verdict, stage timeline, error triage, live tail, and an AI that answers questions about your logs.
</p>

<p align="center">
  <a href="https://pypi.org/project/seemylogs/"><img alt="PyPI" src="https://img.shields.io/pypi/v/seemylogs.svg"></a>
  <img alt="Python" src="https://img.shields.io/pypi/pyversions/seemylogs.svg">
  <img alt="License" src="https://img.shields.io/pypi/l/seemylogs.svg">
</p>

---

Python logs get long and unreadable fast. `seemylogs` reads a folder of log
files and turns each run into something you can actually understand — without
scrolling thousands of lines. No config, no server setup: one command, opens in
your browser.

```bash
pip install seemylogs
seemylogs ./logs
```

→ opens `http://127.0.0.1:8765`

## Features

- **Overview** — the run's story at a glance: a health verdict (clean / warnings
  / critical), key numbers (lines, duration, cost, tokens, errors), a **stage
  timeline** (auto-detected from your log markers), and **error triage** that
  groups similar errors, counts them, and flags which ones recovered. Click any
  error to jump straight to that line.
- **Logs** — a fast, color-coded table (line · time · level · source · message).
  Search, filter by level, and **select lines** for the AI.
- **Insights** — level distribution donut, log-volume-over-time chart, and top
  sources.
- **✦ Ask AI** — select any log lines, ask a question, and chat about them.
  Powered by [Groq](https://groq.com) (bring your own key). Great for "what does
  this error mean and how do I fix it?"
- **Live tail** — watch a growing file update in real time; the indicator blinks
  only while new lines are actually arriving.
- **Tolerant parser** — handles the common Python log formats out of the box,
  plus a generic fallback for anything with a timestamp. Big files stay fast
  (windowed rendering).

## Usage

```bash
seemylogs ./logs                 # serve a folder, open the browser
seemylogs .                      # current folder
seemylogs ./logs --port 9000     # custom port
seemylogs ./logs --no-browser    # don't auto-open
seemylogs ./logs --host 0.0.0.0  # expose on your network
```

`logview` also works as an alias command.

## Ask AI (Groq)

1. Open the **Logs** tab and click lines to select them (Shift-click for a range).
2. Click **✦ Ask AI** → paste your Groq API key ([get one free](https://console.groq.com/keys)).
3. Ask away. Responses stream in; the chat keeps your selected lines as context.

**Privacy:** your key is stored only in your browser's `localStorage`. It's sent
to your own local `seemylogs` server, which forwards the request to Groq — it
never touches any other server. Works behind corporate proxies (uses the OS
certificate store).

Models: `llama-3.3-70b-versatile` (default), `llama-3.1-8b-instant`,
`openai/gpt-oss-120b`, `openai/gpt-oss-20b`.

## Supported log formats

| Format | Example |
|---|---|
| Standard Python | `2026-07-08 12:00:00,123 - myapp - INFO - message` |
| Bare `basicConfig` | `WARNING:root:message` |
| Pipe | `2026-07-02 14:26:52 \| INFO \| services.logger \| message` |
| Bracket | `2026-07-01 11:00:06,960 [INFO] Scraper: message` |
| Multi-column pipe | `time \| LEVEL \| file:line \| function \| message` |
| Anything else | Any line starting with a timestamp; level detected best-effort |

Lines without a leading timestamp (tracebacks, wrapped messages) fold into the
entry above them.

## Development

```bash
git clone https://github.com/sakethwithanh/seemylogs.git
cd seemylogs
pip install -e .
seemylogs ./logs

# build a release
python -m build
python -m twine upload dist/*
```

## Author

Built by **sakethwithanh**
· [GitHub](https://github.com/sakethwithanh)
· [LinkedIn](https://www.linkedin.com/in/saketh-ragirolla-5217b0228/)

## License

MIT — see [LICENSE](LICENSE).
