#!/usr/bin/env python3
"""
free_router.py — OpenAI-compatible Free-Tier AI Router, Auto-Failover,
System/API Doctor, Interactive .env Wizard & Ollama Model Hub.
Part of token-diet-ai by mrxmrx-gsheu3 (MIT License).
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

# Import local sibling helpers cleanly
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
try:
    from token_diet import estimate_tokens, secret_guard, format_savings_card
except Exception:
    estimate_tokens = lambda s: max(1, len(s) // 4)
    secret_guard = lambda s: (s, 0)
    format_savings_card = lambda b, a, m, sr=0, ch=False: ""

PROVIDERS: dict[str, dict[str, Any]] = {
    "ollama": {
        "name": "Ollama (Local / Offline)",
        "base_url": os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
        "env_key": "",
        "signup_url": "https://ollama.com/download",
        "models": {
            "fast": "qwen2.5:1.5b",
            "smart": "qwen2.5:7b",
            "code": "qwen2.5-coder:7b",
        },
        "priority": 1,
    },
    "groq": {
        "name": "Groq (Ultra-Fast Free Tier)",
        "base_url": "https://api.groq.com/openai/v1",
        "env_key": "GROQ_API_KEY",
        "signup_url": "https://console.groq.com/keys",
        "models": {
            "fast": "llama-3.1-8b-instant",
            "smart": "llama-3.3-70b-versatile",
            "code": "llama-3.3-70b-versatile",
        },
        "priority": 2,
    },
    "gemini": {
        "name": "Google AI Studio (Gemini OpenAI-Compatible)",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "env_key": "GEMINI_API_KEY",
        "signup_url": "https://aistudio.google.com/apikey",
        "models": {
            "fast": "gemini-2.0-flash",
            "smart": "gemini-2.5-flash",
            "code": "gemini-2.5-flash",
        },
        "priority": 3,
    },
    "openrouter": {
        "name": "OpenRouter (Free Models)",
        "base_url": "https://openrouter.ai/api/v1",
        "env_key": "OPENROUTER_API_KEY",
        "signup_url": "https://openrouter.ai/keys",
        "models": {
            "fast": "meta-llama/llama-3.2-3b-instruct:free",
            "smart": "meta-llama/llama-3.3-70b-instruct:free",
            "code": "qwen/qwen-2.5-coder-32b-instruct:free",
        },
        "priority": 4,
    },
    "cerebras": {
        "name": "Cerebras (High-Speed Free Tier)",
        "base_url": "https://api.cerebras.ai/v1",
        "env_key": "CEREBRAS_API_KEY",
        "signup_url": "https://cloud.cerebras.ai",
        "models": {
            "fast": "llama3.1-8b",
            "smart": "llama-3.3-70b",
            "code": "llama-3.3-70b",
        },
        "priority": 5,
    },
    "github": {
        "name": "GitHub Models (Free with GitHub Token)",
        "base_url": "https://models.inference.ai.azure.com",
        "env_key": "GITHUB_TOKEN",
        "signup_url": "https://github.com/settings/tokens",
        "models": {
            "fast": "gpt-4o-mini",
            "smart": "gpt-4o",
            "code": "gpt-4o",
        },
        "priority": 6,
    },
}

OLLAMA_CATALOG = [
    ("Phone / Termux (2–4 GB RAM)", "qwen2.5:0.5b", "0.4 GB", "Ultra-light chat & quick summaries"),
    ("Phone / Termux (4 GB RAM)", "qwen2.5:1.5b", "1.0 GB", "Fast everyday assistant"),
    ("Laptop (4–6 GB RAM)", "llama3.2:3b", "2.0 GB", "Balanced speed & reasoning"),
    ("Laptop (8 GB RAM)", "qwen2.5:7b", "4.7 GB", "Strong general-purpose & Arabic"),
    ("Coding (8 GB RAM)", "qwen2.5-coder:7b", "4.7 GB", "Best local coding model under 5 GB"),
    ("Workstation (16+ GB RAM)", "deepseek-r1:14b", "9.0 GB", "Deep reasoning & math"),
]


def load_dotenv(env_path: Path | None = None) -> dict[str, str]:
    loaded: dict[str, str] = {}
    candidates = [env_path] if env_path else [Path.cwd() / ".env", Path.home() / ".token-diet" / ".env"]
    for p in candidates:
        if p and p.exists():
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                s = line.strip()
                if not s or s.startswith("#") or "=" not in s:
                    continue
                k, v = s.split("=", 1)
                k = k.strip()
                v = v.strip().strip("'\"")
                if k and v and k not in os.environ:
                    os.environ[k] = v
                if k:
                    loaded[k] = v
    return loaded


def check_ollama(timeout: float = 1.5) -> tuple[bool, list[str]]:
    url = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/") + "/api/tags"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
            return True, models
    except Exception:
        return False, []


def http_chat(base_url: str, api_key: str, model: str, prompt: str, timeout: int = 45) -> tuple[str, float]:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = json.dumps(
        {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3,
        }
    ).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    elapsed = (time.monotonic() - t0) * 1000.0
    text = data["choices"][0]["message"]["content"]
    return text, elapsed


def cmd_doctor(ping: bool = False) -> int:
    load_dotenv()
    disk = shutil.disk_usage(Path.home())
    print("=== token-diet-ai System & API Doctor ===")
    print(f"OS:       {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"Python:   {platform.python_version()}")
    print(f"CPUs:     {os.cpu_count() or 'unknown'}")
    print(f"Disk Free:{disk.free / (1024**3): .2f} GB / {disk.total / (1024**3):.2f} GB")
    print(f"Tools:    git={'OK' if shutil.which('git') else 'missing'} | "
          f"ollama={'OK' if shutil.which('ollama') else 'missing'} | "
          f"ffmpeg={'OK' if shutil.which('ffmpeg') else 'missing'}")
    print()

    ollama_up, models = check_ollama()
    print(f"[ollama]  {'ONLINE' if ollama_up else 'OFFLINE'} | models: {', '.join(models) if models else 'none'}")

    for pid, info in sorted(PROVIDERS.items(), key=lambda kv: kv[1]["priority"]):
        if pid == "ollama":
            continue
        env_key = info["env_key"]
        key_val = os.getenv(env_key, "").strip()
        status = "CONFIGURED" if key_val else "MISSING KEY"
        extra = ""
        if ping and key_val:
            try:
                _, ms = http_chat(info["base_url"], key_val, info["models"]["fast"], "Reply with OK only.", timeout=15)
                extra = f" | PING OK ({ms:.0f} ms)"
            except urllib.error.HTTPError as e:
                extra = f" | HTTP {e.code}"
            except Exception as e:
                extra = f" | ERR: {type(e).__name__}"
        print(f"[{pid:<10}] {status:<12} ({env_key}){extra}")
        if not key_val:
            print(f"             Get free key: {info['signup_url']}")
    return 0


def cmd_ollama_models(pull_name: str | None = None) -> int:
    print("=== Recommended Ollama Models (by Device RAM) ===")
    print("| Device / RAM | Model | Approx Size | Best For |")
    print("| --- | --- | ---: | --- |")
    for tier, model, size, desc in OLLAMA_CATALOG:
        print(f"| {tier} | `{model}` | {size} | {desc} |")
    print("\nPull any model with:")
    print("  ollama pull qwen2.5:1.5b")
    print("  ollama pull qwen2.5-coder:7b")

    if pull_name:
        if not shutil.which("ollama"):
            print("\nOllama is not installed on this device. Install from https://ollama.com/download", file=sys.stderr)
            return 1
        print(f"\nRunning: ollama pull {pull_name}")
        return subprocess.call(["ollama", "pull", pull_name])
    return 0


def cmd_wizard() -> int:
    out_path = Path.home() / ".token-diet" / ".env"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# token-diet-ai API keys (NEVER commit this file to Git!)"]
    print("=== token-diet-ai Interactive Free API Setup Wizard ===")
    print("Press Enter to skip any provider you don't use.\n")
    for pid, info in sorted(PROVIDERS.items(), key=lambda kv: kv[1]["priority"]):
        if pid == "ollama":
            continue
        print(f"{info['name']} -> {info['signup_url']}")
        val = input(f"  Paste {info['env_key']}: ").strip()
        if val:
            lines.append(f"{info['env_key']}={val}")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        os.chmod(out_path, 0o600)
    except Exception:
        pass
    print(f"\nSaved securely to: {out_path}")
    print("Run `python3 scripts/free_router.py --doctor` to verify.")
    return 0


def cmd_ask(prompt: str, tier: str = "fast", preferred: str | None = None, guard: bool = True) -> int:
    load_dotenv()
    raw_tok = estimate_tokens(prompt)
    masked = 0
    if guard:
        prompt, masked = secret_guard(prompt)
    ollama_up, local_models = check_ollama()

    order = sorted(PROVIDERS.keys(), key=lambda k: PROVIDERS[k]["priority"])
    if preferred and preferred in PROVIDERS:
        order.remove(preferred)
        order.insert(0, preferred)

    errors = []
    for pid in order:
        info = PROVIDERS[pid]
        if pid == "ollama":
            if not ollama_up:
                continue
            model = local_models[0] if local_models else info["models"][tier]
            key = "ollama"
        else:
            key = os.getenv(info["env_key"], "").strip()
            if not key:
                continue
            model = info["models"][tier]
        try:
            text, ms = http_chat(info["base_url"], key, model, prompt)
            print(text)
            sec_note = f" | Secrets masked: {masked}" if masked else ""
            print(
                f"\n[free-router | {pid}:{model} | {ms:.0f} ms | ~{raw_tok} in tok{sec_note}]",
                file=sys.stderr,
            )
            return 0
        except urllib.error.HTTPError as e:
            errors.append(f"{pid}: HTTP {e.code} (failing over)")
        except Exception as e:
            errors.append(f"{pid}: {type(e).__name__} (failing over)")

    print("No configured provider succeeded.", file=sys.stderr)
    if errors:
        print("Attempted: " + " -> ".join(errors), file=sys.stderr)
    print("Run `python3 scripts/free_router.py --wizard` or start Ollama locally.", file=sys.stderr)
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="token-diet-ai — Free AI Router, Auto-Failover, Doctor & Ollama Hub.")
    parser.add_argument("--doctor", action="store_true", help="Inspect OS, disk, Ollama & configured API keys")
    parser.add_argument("--ping", action="store_true", help="With --doctor, test live API latency")
    parser.add_argument("--wizard", action="store_true", help="Interactive .env setup wizard for free API keys")
    parser.add_argument("--ollama-models", action="store_true", help="List recommended Ollama models by RAM")
    parser.add_argument("--pull", type=str, default=None, help="Pull an Ollama model by name (e.g. qwen2.5:1.5b)")
    parser.add_argument("--ask", type=str, default=None, help="Send prompt with automatic free-provider failover")
    parser.add_argument("--tier", choices=["fast", "smart", "code"], default="fast", help="Model tier selection")
    parser.add_argument("--provider", choices=list(PROVIDERS.keys()), default=None, help="Preferred provider first")
    parser.add_argument("--no-guard", action="store_true", help="Disable Secret Guard scrubbing")
    args = parser.parse_args()

    if args.doctor:
        return cmd_doctor(ping=args.ping)
    if args.wizard:
        return cmd_wizard()
    if args.ollama_models or args.pull:
        return cmd_ollama_models(pull_name=args.pull)
    if args.ask:
        return cmd_ask(args.ask, tier=args.tier, preferred=args.provider, guard=not args.no_guard)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
