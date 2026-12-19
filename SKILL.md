---
name: token-diet-ai
description: Zero-dependency Token Diet compressor (60-85% token reduction), Secret Guard, local disk cache, savings ledger, OpenAI-compatible Free AI Router with auto-failover (Ollama, Groq, Gemini, OpenRouter Free, Cerebras, GitHub Models), system/API doctor, and Termux launcher.
---

# token-diet-ai

Use this skill whenever the user wants to **save LLM tokens**, compress JSON/logs/code/HTML/diffs before sending to an AI model, scrub secrets/API keys, check system/storage/API status, route prompts across **free-tier OpenAI-compatible APIs** with automatic `429` failover, or manage local **Ollama** models.

## Operating Modes

### Mode 1 — Local / CLI / Termux (Full Power)
When shell/Python execution is available, run the zero-dependency scripts directly:

1. **Compress before reading** (`scripts/token_diet.py`):
   - JSON: `python3 scripts/token_diet.py file.json --compact --guard --cache`
   - Logs: `python3 scripts/token_diet.py app.log --log --guard`
   - Code outline: `python3 scripts/token_diet.py app.py --outline`
   - Git diff only: `git diff | python3 scripts/token_diet.py --diff --guard`
   - HTML to Markdown: `python3 scripts/token_diet.py page.html --html`
   - Context pack: `python3 scripts/token_diet.py notes.txt --pack`
   - Chunker: `python3 scripts/token_diet.py big.txt --chunk 1200`
   - Benchmark: `python3 scripts/token_diet.py --bench`
   - Cumulative savings: `python3 scripts/token_diet.py --stats`

2. **Free AI Router, Doctor & Ollama Hub** (`scripts/free_router.py`):
   - System, disk & API status: `python3 scripts/free_router.py --doctor` (add `--ping` to test latency)
   - Interactive `.env` setup: `python3 scripts/free_router.py --wizard`
   - Recommended Ollama models by RAM: `python3 scripts/free_router.py --ollama-models`
   - Pull an Ollama model (when Ollama is installed): `python3 scripts/free_router.py --pull qwen2.5:1.5b`
   - Ask with auto-failover & Secret Guard: `python3 scripts/free_router.py --ask "prompt" --tier fast|smart|code`

3. **Termux interactive menu**:
   - `bash termux_run.sh`

### Mode 2 — Cloud Chat Fallback (Gemini App / ChatGPT Web)
If local shell execution is unavailable:
- **Never claim** to run `git clone`, `ollama pull`, or shell commands inside a restricted cloud sandbox.
- Apply **Token Diet rules directly in chat**:
  - Strip boilerplate, nulls, empty fields, and repeated log lines before answering.
  - Extract only critical errors, warnings, and actionable diffs.
  - Redact any pasted API keys/tokens immediately and warn the user to rotate them.
  - Use the built-in web search tool when asked about current free-tier API limits or official signup URLs.
  - Output concise, structured, human-like expert responses with clean design & RTL-safe Arabic when writing in Arabic.

## Safety & Design Standards
- Always run **Secret Guard** (`--guard`) before sending code or logs to external APIs.
- Never commit `.env` or hardcode real API keys.
- Prefer direct, concise, human-friendly answers and clean, high-contrast UI/code.
