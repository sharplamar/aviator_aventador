# Flight Risk — Crash Game Demo (Flask)

A simple Aviator-style **crash** game demo for academic purposes. It shows:
- Server-Sent Events (SSE) for real-time multiplier streaming.
- A "provably-fair" style seed commit + reveal workflow.
- Minimal in-memory balance and round state.

## Quick start

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows
# .venv\Scripts\activate

pip install -r requirements.txt
python app.py
# open http://127.0.0.1:5000
```

## Modify to make it your own

- Change UI text, colors, timing or growth curve in `static/css/styles.css` and `static/js/main.js`.
- Tweak crash distribution in `compute_bust_multiplier()` in `app.py`.
- Rename the project and branding in `templates/index.html` (`Flight Risk`).

## Important
This is a teaching/demo sample, not production-ready. No user accounts, security hardening, or persistence included.
