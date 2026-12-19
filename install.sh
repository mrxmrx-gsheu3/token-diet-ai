#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="token-diet-ai"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

install_to() {
  local target="$1"
  mkdir -p "$target"
  cp -r "$SRC_DIR"/* "$target/"
  cp -f "$SRC_DIR/.env.example" "$target/" 2>/dev/null || true
  chmod +x "$target/scripts/"*.py "$target/termux_run.sh" 2>/dev/null || true
  echo "[+] Installed $SKILL_NAME -> $target"
}

MODE="${1:---all}"
case "$MODE" in
  --claude)   install_to "$HOME/.claude/skills/$SKILL_NAME" ;;
  --gemini)   install_to "$HOME/.gemini/skills/$SKILL_NAME" ;;
  --codex)    install_to "$HOME/.codex/skills/$SKILL_NAME" ;;
  --cursor)   mkdir -p ".cursor/rules" && cp -f "$SRC_DIR/.cursor/rules/$SKILL_NAME.mdc" ".cursor/rules/" && echo "[+] Installed Cursor rule" ;;
  --windsurf) mkdir -p ".windsurf/rules" && cp -f "$SRC_DIR/.windsurf/rules/$SKILL_NAME.md" ".windsurf/rules/" && echo "[+] Installed Windsurf rule" ;;
  --all)
    install_to "$HOME/.claude/skills/$SKILL_NAME"
    install_to "$HOME/.gemini/skills/$SKILL_NAME"
    install_to "$HOME/.codex/skills/$SKILL_NAME"
    echo "[+] Done! Run: python3 $HOME/.claude/skills/$SKILL_NAME/scripts/token_diet.py --bench"
    ;;
  *)
    echo "Usage: bash install.sh [--all|--claude|--gemini|--codex|--cursor|--windsurf]"
    exit 1
    ;;
esac
