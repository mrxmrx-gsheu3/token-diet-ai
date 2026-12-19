#!/usr/bin/env python3
"""
termux_menu.py — Friendly numbered Termux / CLI launcher for token-diet-ai.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIET = str(ROOT / "token_diet.py")
ROUTER = str(ROOT / "free_router.py")


def main() -> int:
    while True:
        print("\n=== token-diet-ai (Termux Menu) ===")
        print("1) Compress JSON file (--compact --guard --cache)")
        print("2) Log Sniper — extract errors (--log --guard)")
        print("3) Code Outline (--outline)")
        print("4) Clean HTML -> Markdown (--html)")
        print("5) Run Live Benchmark (--bench)")
        print("6) Show Total Token Savings (--stats)")
        print("7) System & Free API Doctor (--doctor)")
        print("8) Setup Free API Keys Wizard (--wizard)")
        print("9) Ollama Models Catalog (--ollama-models)")
        print("10) Ask AI with Auto-Failover (--ask)")
        print("0) Exit")
        choice = input("\nSelect [0-10]: ").strip()
        if choice == "0":
            return 0
        if choice in {"1", "2", "3", "4"}:
            fp = input("File path: ").strip()
            flag = {"1": "--compact", "2": "--log", "3": "--outline", "4": "--html"}[choice]
            cmd = [sys.executable, DIET, fp, flag, "--guard", "--cache"]
            subprocess.call(cmd)
        elif choice == "5":
            subprocess.call([sys.executable, DIET, "--bench"])
        elif choice == "6":
            subprocess.call([sys.executable, DIET, "--stats"])
        elif choice == "7":
            subprocess.call([sys.executable, ROUTER, "--doctor"])
        elif choice == "8":
            subprocess.call([sys.executable, ROUTER, "--wizard"])
        elif choice == "9":
            subprocess.call([sys.executable, ROUTER, "--ollama-models"])
        elif choice == "10":
            prompt = input("Your prompt: ").strip()
            tier = input("Tier (fast/smart/code) [fast]: ").strip() or "fast"
            subprocess.call([sys.executable, ROUTER, "--ask", prompt, "--tier", tier])
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    raise SystemExit(main())
