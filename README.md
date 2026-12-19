<div align="center">

<img src="./assets/banner.jpg" alt="token-diet-ai banner" width="100%" />

# token-diet-ai

**Cut LLM tokens by 60–98%, guard leaked API keys, route across 6 free-tier OpenAI-compatible AI providers with automatic failover, and manage local Ollama models — zero mandatory dependencies.**

[English](./README.md) · [العربية](./README.ar.md)

[![GitHub Stars](https://img.shields.io/github/stars/mrxmrx-gsheu3/token-diet-ai?style=for-the-badge&color=22C55E&labelColor=09090B)](https://github.com/mrxmrx-gsheu3/token-diet-ai/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/mrxmrx-gsheu3/token-diet-ai?style=for-the-badge&color=06B6D4&labelColor=09090B)](https://github.com/mrxmrx-gsheu3/token-diet-ai/network/members)
[![License: MIT](https://img.shields.io/badge/License-MIT-white?style=for-the-badge&labelColor=09090B)](./LICENSE)
[![Benchmark](https://img.shields.io/badge/Verified_Savings-83.6%25-22C55E?style=for-the-badge&labelColor=09090B)](#-live-benchmark)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero_stdlib-06B6D4?style=for-the-badge&labelColor=09090B)](#-quick-install)

<br/>

![Claude Code](https://img.shields.io/badge/Claude_Code-D97757?style=flat-square&logo=anthropic&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini_CLI-4285F4?style=flat-square&logo=googlegemini&logoColor=white)
![Cursor](https://img.shields.io/badge/Cursor-000000?style=flat-square&logo=cursor&logoColor=white)
![Codex](https://img.shields.io/badge/OpenAI_Codex-10A37F?style=flat-square&logo=openai&logoColor=white)
![Windsurf](https://img.shields.io/badge/Windsurf-09B6A2?style=flat-square)
![Ollama](https://img.shields.io/badge/Ollama-FFFFFF?style=flat-square&logo=ollama&logoColor=000000)
![Termux](https://img.shields.io/badge/Termux_Android-000000?style=flat-square&logo=android&logoColor=3DDC84)

</div>

---

## Live Benchmark

Actual output from running `python3 scripts/token_diet.py --bench` (pure Python 3 standard library):

| Mode | Before (tok) | After (tok) | Saved |
| --- | ---: | ---: | ---: |
| JSON (`--compact`) | 1,429 | 589 | **-58.8%** |
| Logs (`--log`) | 2,225 | 43 | **-98.1%** |
| HTML (`--html`) | 78 | 26 | **-66.7%** |
| Code (`--outline`) | 477 | 33 | **-93.1%** |
| **TOTAL** | **4,209** | **691** | **-83.6%** |

---

## Architecture

<p align="center">
  <img src="./assets/architecture.jpg" alt="token-diet-ai architecture" width="100%" />
</p>

## Terminal & Savings Card Preview

<p align="center">
  <img src="./assets/preview.jpg" alt="token-diet-ai preview" width="100%" />
</p>

---

## All 20 Features Included

### 1. Token Diet Engine (`scripts/token_diet.py`)
1. **Smart JSON Compactor (`--compact`)** — strips `null`, `""`, `[]`, `{}`, `0`, `false` and excess whitespace.
2. **Log Sniper (`--log`)** — deduplicates noisy logs and extracts only critical errors & warnings with repeat counts.
3. **Code Outline (`--outline`)** — extracts imports, classes, functions, types, and line numbers across Python, JS/TS, Go, and Rust.
4. **Diff Compressor (`--diff`)** — strips unchanged context lines from unified diffs.
5. **HTML → Clean Markdown (`--html`)** — removes `<script>`, `<style>`, ads, and tags.
6. **Context Pack (`--pack`)** — distills long conversations/notes into compact unique points.
7. **Live Savings Card (`--stats`)** — tracks cumulative tokens and estimated USD saved in `~/.token-diet/stats.json`.
8. **Local Disk Cache (`--cache`)** — SHA-256 cache in `~/.token-diet/cache/` (repeat queries cost **0 extra tokens**).
9. **Smart Chunker (`--chunk N`)** — splits huge files cleanly by token budget without breaking lines.

### 2. Free AI Router, Security & Ollama Hub (`scripts/free_router.py`)
10. **Unified OpenAI-Compatible Router (`--ask`)** — one interface for Ollama, Groq, Gemini, OpenRouter Free, Cerebras, and GitHub Models.
11. **Auto-Failover** — seamlessly falls over to the next configured free provider on `429 Rate Limit` or errors.
12. **System & API Doctor (`--doctor` / `--ping`)** — checks OS, CPU, free disk, Ollama status, and live API latency.
13. **Smart Tier Selection (`--tier fast|smart|code`)** — routes simple tasks to ultra-fast models and coding to stronger models.
14. **Ollama Local Hub (`--ollama-models` / `--pull`)** — offline catalog sorted by RAM (Termux 2GB → Workstation 16GB+).
15. **Secret Guard (`--guard`)** — automatically masks OpenAI, Groq, Gemini, OpenRouter, GitHub, AWS keys & Bearer tokens.

### 3. Developer Experience & Ecosystem
16. **Interactive Setup Wizard (`--wizard`)** — builds `~/.token-diet/.env` securely (`chmod 600`) with official signup links.
17. **Termux Interactive Menu (`termux_run.sh`)** — tap-friendly numbered menu for Android Termux.
18. **Built-in Benchmark (`--bench`)** — reproducible before/after token savings table.
19. **Universal AI Rules** — ready-to-use `SKILL.md`, `AGENTS.md`, Cursor `.mdc`, Windsurf, Copilot, `install.sh`, `install.ps1`.
20. **Cloud Chat Fallback (`CHAT_PROMPT.txt`)** — works inside Gemini App / ChatGPT Web even without terminal access.

---

## Supported Free-Tier Providers (`API_URL` & Official Keys)

| Provider | OpenAI-Compatible `API_URL` | Env Key | Official Free Signup |
| --- | --- | --- | --- |
| **Ollama (Local)** | `http://localhost:11434/v1` | None required | [ollama.com/download](https://ollama.com/download) |
| **Groq** | `https://api.groq.com/openai/v1` | `GROQ_API_KEY` | [console.groq.com/keys](https://console.groq.com/keys) |
| **Google AI Studio (Gemini)** | `https://generativelanguage.googleapis.com/v1beta/openai` | `GEMINI_API_KEY` | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) |
| **OpenRouter (Free Models)** | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` | [openrouter.ai/keys](https://openrouter.ai/keys) |
| **Cerebras** | `https://api.cerebras.ai/v1` | `CEREBRAS_API_KEY` | [cloud.cerebras.ai](https://cloud.cerebras.ai) |
| **GitHub Models** | `https://models.inference.ai.azure.com` | `GITHUB_TOKEN` | [github.com/settings/tokens](https://github.com/settings/tokens) |

> **Security note:** Never commit `.env` or paste real API keys into public chats or repositories. Use `--guard` and keep keys inside `~/.token-diet/.env`.

---

## Quick Install

### Universal — Skills CLI (`npx`)
```bash
npx skills add mrxmrx-gsheu3/token-diet-ai
```

### All AI Agents at Once (Linux / macOS / WSL)
```bash
git clone https://github.com/mrxmrx-gsheu3/token-diet-ai.git && cd token-diet-ai && bash install.sh --all
```

### Claude Code
```bash
git clone https://github.com/mrxmrx-gsheu3/token-diet-ai.git ~/.claude/skills/token-diet-ai
```

### Gemini CLI
```bash
git clone https://github.com/mrxmrx-gsheu3/token-diet-ai.git ~/.gemini/skills/token-diet-ai
```

### Cursor
```bash
git clone https://github.com/mrxmrx-gsheu3/token-diet-ai.git /tmp/token-diet-ai && bash /tmp/token-diet-ai/install.sh --cursor
```

### Termux (Android)
```bash
pkg update -y && pkg install -y python git && git clone https://github.com/mrxmrx-gsheu3/token-diet-ai.git && cd token-diet-ai && bash termux_run.sh
```

---

## Quick Usage

```bash
# Run live benchmark
python3 scripts/token_diet.py --bench

# Compress JSON, mask secrets & cache locally
python3 scripts/token_diet.py data.json --compact --guard --cache

# Extract only unique errors from huge logs
python3 scripts/token_diet.py server.log --log --guard

# Inspect OS, free disk, Ollama & configured API keys
python3 scripts/free_router.py --doctor

# Setup free API keys interactively
python3 scripts/free_router.py --wizard

# Ask AI with automatic failover across configured free providers
python3 scripts/free_router.py --ask "Explain Python decorators in 3 lines" --tier fast
```

<div align="center">
  <sub>Made with ❤️ by <a href="https://github.com/mrxmrx-gsheu3">mrxmrx-gsheu3</a> · MIT License · Zero mandatory dependencies · Star ⭐ if it saved you tokens!</sub>
</div>
