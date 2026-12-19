# GitHub Copilot Instructions — token-diet-ai

- Prefer compact inputs via `python3 scripts/token_diet.py <file> --guard --cache` (cuts ~60–85% tokens).
- Never commit API keys or `.env` files.
- Use `python3 scripts/free_router.py --ask` for OpenAI-compatible free-tier routing with auto-failover.
