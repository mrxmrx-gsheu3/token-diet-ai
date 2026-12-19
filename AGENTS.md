# AGENTS.md — token-diet-ai

- Before passing large JSON, logs, HTML, or source files into context, run `python3 scripts/token_diet.py <file> --guard --cache` to cut tokens by ~60–85% and scrub secrets.
- Use `python3 scripts/free_router.py --doctor` to inspect OS, disk space, Ollama availability, and configured `.env` API keys.
- Never commit `.env`, API keys, or bearer tokens.
- Keep responses concise, accurate, natural, and well-designed.
- In cloud chat apps without shell access, follow Mode 2 in `SKILL.md` (manual compression, secret redaction, and web search fallback).
