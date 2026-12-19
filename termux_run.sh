#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if ! command -v python3 >/dev/null 2>&1; then
  echo "Installing Python..."
  pkg update -y && pkg install -y python
fi
python3 "$ROOT/scripts/termux_menu.py"
