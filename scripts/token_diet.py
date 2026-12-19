#!/usr/bin/env python3
"""
token_diet.py — Zero-dependency Token Compression, Secret Guard, Local Cache & Savings Ledger.
Part of token-diet-ai by mrxmrx-gsheu3 (MIT License).
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

STATE_DIR = Path.home() / ".token-diet"
CACHE_DIR = STATE_DIR / "cache"
STATS_FILE = STATE_DIR / "stats.json"

# Rough USD cost per 1M input tokens (illustrative average across frontier APIs)
DEFAULT_USD_PER_1M = 3.0


def ensure_state() -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)


def estimate_tokens(text: str) -> int:
    """Fast heuristic token estimator (~4 chars/token for English/code, ~2.5 for non-ASCII)."""
    if not text:
        return 0
    ascii_chars = sum(1 for ch in text if ord(ch) < 128)
    non_ascii = len(text) - ascii_chars
    return max(1, round(ascii_chars / 4.0 + non_ascii / 2.2))


# ── Feature 15: Secret Guard ──────────────────────────────────────────────────
SECRET_PATTERNS = [
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}\b"), "[REDACTED_API_KEY]"),
    (re.compile(r"\bsk-or-v1-[A-Za-z0-9_\-]{16,}\b"), "[REDACTED_OPENROUTER_KEY]"),
    (re.compile(r"\bgsk_[A-Za-z0-9_\-]{16,}\b"), "[REDACTED_GROQ_KEY]"),
    (re.compile(r"\bAIza[0-9A-Za-z_\-]{25,}\b"), "[REDACTED_GOOGLE_KEY]"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED_AWS_KEY]"),
    (re.compile(r"(?i)(bearer\s+)[A-Za-z0-9\-._~+/]+=*"), r"\1[REDACTED_TOKEN]"),
    (
        re.compile(r"(?i)((?:api[_-]?key|secret|token|password)\s*[:=]\s*['\"]?)([^'\"\s,;]{10,})(['\"]?)"),
        r"\1[REDACTED]\3",
    ),
]


def secret_guard(text: str) -> tuple[str, int]:
    """Scrub likely API keys, tokens, and secrets before text leaves the machine."""
    hits = 0
    out = text
    for pattern, repl in SECRET_PATTERNS:
        out, n = pattern.subn(repl, out)
        hits += n
    return out, hits


# ── Feature 1: Smart JSON Compactor ───────────────────────────────────────────
def compact_obj(obj: Any) -> Any:
    if isinstance(obj, dict):
        cleaned = {}
        for k, v in obj.items():
            cv = compact_obj(v)
            if cv in (None, "", [], {}, 0, False) and not isinstance(cv, bool):
                continue
            if cv is False:
                continue
            cleaned[k] = cv
        return cleaned
    if isinstance(obj, list):
        items = [compact_obj(x) for x in obj]
        items = [x for x in items if x not in (None, "", [], {})]
        return items
    if isinstance(obj, str):
        return " ".join(obj.split()) if len(obj) > 120 else obj.strip()
    return obj


def compact_json(raw: str) -> str:
    data = json.loads(raw)
    compacted = compact_obj(data)
    return json.dumps(compacted, ensure_ascii=False, separators=(",", ":"))


# ── Feature 2: Log Sniper ─────────────────────────────────────────────────────
LOG_IMPORTANT = re.compile(
    r"(?i)\b(error|err|exception|traceback|fatal|crit|critical|warn|warning|fail|failed|panic|timeout|429|500|502|503|401|403)\b"
)
TS_PREFIX = re.compile(r"^\s*\[?\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?Z?\]?\s*")


def log_sniper(raw: str, max_lines: int = 120) -> str:
    lines = raw.splitlines()
    if not lines:
        return ""
    counts: Counter[str] = Counter()
    important: list[str] = []
    seen: set[str] = set()
    for line in lines:
        s = line.strip()
        if not s:
            continue
        norm = TS_PREFIX.sub("", s)
        counts[norm] += 1
        if LOG_IMPORTANT.search(s) or s.startswith(("File ", "Traceback", "  at ", "Caused by:")):
            if norm not in seen:
                seen.add(norm)
                important.append(norm)
    out = [f"# Log Summary: {len(lines)} lines -> {len(important)} unique critical lines"]
    if important:
        out.append("## Errors & Warnings")
        for norm in important[:max_lines]:
            c = counts[norm]
            suffix = f" (x{c})" if c > 1 else ""
            out.append(f"- {norm}{suffix}")
    else:
        top = counts.most_common(min(20, max_lines))
        out.append("## Top Repeated Lines (No errors detected)")
        for norm, c in top:
            suffix = f" (x{c})" if c > 1 else ""
            out.append(f"- {norm}{suffix}")
    return "\n".join(out)


# ── Feature 3: Code Outline Extractor ─────────────────────────────────────────
OUTLINE_PATTERNS = re.compile(
    r"^\s*(?:"
    r"from\s+\S+\s+import\s+.+|"
    r"import\s+.+|"
    r"(?:async\s+)?def\s+\w+\s*\([^)]*\)(?:\s*->\s*[^:]+)?:|"
    r"class\s+\w+(?:\([^)]*\))?:|"
    r"(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s+\w+\s*\([^)]*\)|"
    r"(?:export\s+)?class\s+\w+(?:\s+extends\s+\w+)?|"
    r"(?:export\s+)?(?:interface|type)\s+\w+|"
    r"func\s+(?:\([^)]+\)\s+)?\w+\s*\([^)]*\)|"
    r"pub\s+(?:async\s+)?(?:fn|struct|enum|trait)\s+\w+|"
    r"(?:fn|struct|enum|impl)\s+\w+"
    r")"
)


def code_outline(raw: str) -> str:
    kept = []
    for i, line in enumerate(raw.splitlines(), 1):
        stripped = line.rstrip()
        if OUTLINE_PATTERNS.match(stripped):
            kept.append(f"L{i}: {stripped}")
    if not kept:
        return "\n".join(raw.splitlines()[:40])
    return "\n".join(kept)


# ── Feature 4: Diff Compressor ────────────────────────────────────────────────
def compress_diff(raw: str) -> str:
    kept = []
    for line in raw.splitlines():
        if line.startswith(("diff --git", "--- ", "+++ ", "@@ ", "+", "-")):
            kept.append(line)
    return "\n".join(kept) if kept else raw.strip()


# ── Feature 5: HTML -> Clean Markdown ─────────────────────────────────────────
def html_to_md(raw: str) -> str:
    text = re.sub(r"(?is)<(script|style|noscript|svg|iframe|head).*?>.*?</\1>", "", raw)
    text = re.sub(r"(?s)<!--.*?-->", "", text)
    text = re.sub(r"(?is)<h([1-6])[^>]*>(.*?)</h\1>", lambda m: "\n" + "#" * int(m.group(1)) + " " + re.sub(r"<[^>]+>", "", m.group(2)).strip() + "\n", text)
    text = re.sub(r"(?is)<li[^>]*>(.*?)</li>", lambda m: "\n- " + re.sub(r"<[^>]+>", "", m.group(1)).strip(), text)
    text = re.sub(r"(?is)<(?:p|div|br|tr|section|article)[^>]*>", "\n", text)
    text = re.sub(r"(?s)<[^>]+>", "", text)
    text = html.unescape(text)
    lines = [" ".join(ln.split()) for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    return "\n".join(lines)


# ── Feature 6: Context Pack ───────────────────────────────────────────────────
def context_pack(raw: str, max_lines: int = 12) -> str:
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    seen: set[str] = set()
    unique = []
    for ln in lines:
        key = re.sub(r"\W+", " ", ln.lower()).strip()
        if not key or key in seen:
            continue
        seen.add(key)
        unique.append(ln)
    if len(unique) <= max_lines:
        return "\n".join(f"- {ln}" for ln in unique)
    # Keep beginning (goal), middle highlights, and latest state
    head = unique[:4]
    tail = unique[-4:]
    mid_candidates = unique[4:-4]
    step = max(1, len(mid_candidates) // max(1, max_lines - 8))
    mid = mid_candidates[::step][: max(0, max_lines - 8)]
    packed = head + mid + tail
    return "# Context Pack\n" + "\n".join(f"- {ln}" for ln in packed)


# ── Feature 9: Smart Chunker ──────────────────────────────────────────────────
def chunk_text(raw: str, token_budget: int = 1200) -> list[str]:
    char_budget = max(200, token_budget * 4)
    lines = raw.splitlines(keepends=True)
    chunks: list[str] = []
    buf: list[str] = []
    size = 0
    for ln in lines:
        if size + len(ln) > char_budget and buf:
            chunks.append("".join(buf))
            buf = [ln]
            size = len(ln)
        else:
            buf.append(ln)
            size += len(ln)
    if buf:
        chunks.append("".join(buf))
    return chunks


# ── Feature 7: Savings Ledger ─────────────────────────────────────────────────
def record_savings(before_tok: int, after_tok: int, mode: str, cache_hit: bool = False) -> dict[str, Any]:
    ensure_state()
    saved = max(0, before_tok - after_tok) if not cache_hit else before_tok
    stats = {"runs": 0, "before_tokens": 0, "after_tokens": 0, "saved_tokens": 0, "cache_hits": 0, "modes": {}}
    if STATS_FILE.exists():
        try:
            stats = json.loads(STATS_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    stats["runs"] = stats.get("runs", 0) + 1
    stats["before_tokens"] = stats.get("before_tokens", 0) + before_tok
    stats["after_tokens"] = stats.get("after_tokens", 0) + (0 if cache_hit else after_tok)
    stats["saved_tokens"] = stats.get("saved_tokens", 0) + saved
    if cache_hit:
        stats["cache_hits"] = stats.get("cache_hits", 0) + 1
    modes = stats.setdefault("modes", {})
    modes[mode] = modes.get(mode, 0) + 1
    STATS_FILE.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    return stats


def format_savings_card(before_tok: int, after_tok: int, mode: str, secrets_redacted: int = 0, cache_hit: bool = False) -> str:
    saved = before_tok if cache_hit else max(0, before_tok - after_tok)
    pct = 100.0 if cache_hit and before_tok > 0 else (saved / before_tok * 100.0 if before_tok > 0 else 0.0)
    usd = saved / 1_000_000 * DEFAULT_USD_PER_1M
    tag = "CACHE HIT (0 extra tokens)" if cache_hit else mode
    sec = f" · Secrets masked: {secrets_redacted}" if secrets_redacted else ""
    return (
        f"[token-diet-ai | {tag}] "
        f"Before: {before_tok:,} tok -> After: {0 if cache_hit else after_tok:,} tok "
        f"| Saved: {saved:,} tok ({pct:.1f}%) ~ ${usd:.4f}{sec}"
    )


# ── Feature 8: Local Disk Cache ───────────────────────────────────────────────
def cache_key(raw: str, mode: str) -> str:
    return hashlib.sha256(f"{mode}\n{raw}".encode("utf-8", errors="replace")).hexdigest()[:24]


def cache_get(key: str) -> str | None:
    path = CACHE_DIR / f"{key}.txt"
    if path.exists():
        return path.read_text(encoding="utf-8")
    return None


def cache_set(key: str, value: str) -> None:
    ensure_state()
    (CACHE_DIR / f"{key}.txt").write_text(value, encoding="utf-8")


# ── Feature 18: Built-in Real Benchmark ───────────────────────────────────────
def run_benchmark() -> None:
    sample_json = json.dumps(
        {
            "status": "ok",
            "cursor": None,
            "warnings": [],
            "meta": {"debug": False, "empty": "", "trace": None, "zero": 0},
            "items": [
                {
                    "id": i,
                    "title": f"Item {i} with long repeated spacing     for benchmark testing",
                    "description": None,
                    "tags": [],
                    "views": 1000 + i,
                    "archived": False,
                    "extra_empty": "",
                }
                for i in range(1, 26)
            ],
        },
        indent=2,
    )
    sample_log = "\n".join(
        [f"2026-12-19T12:00:{i%60:02d}Z INFO heartbeat ok worker=1" for i in range(180)]
        + [
            "2026-12-19T12:03:01Z ERROR Database connection timeout host=db1",
            "2026-12-19T12:03:02Z ERROR Database connection timeout host=db1",
            "2026-12-19T12:03:05Z WARN HTTP 429 rate limit exceeded provider=groq",
            "2026-12-19T12:03:06Z ERROR Database connection timeout host=db1",
        ]
    )
    sample_html = (
        "<html><head><title>Demo</title><style>body{color:#fff;font-size:14px;}</style>"
        "<script>console.log('ads tracking script '.repeat(40));</script></head>"
        "<body><h1>token-diet-ai Benchmark</h1><p>Clean Markdown output.</p>"
        "<ul><li>Save tokens fast</li><li>Zero API required</li><li>Works on Termux</li></ul>"
        "</body></html>"
    )
    sample_py = "\n".join(
        [
            "import json",
            "from pathlib import Path",
            "",
            "class Compressor:",
            "    def run(self, text: str) -> str:",
            *[f"        line_{i} = 'processing step {i}'" for i in range(35)],
            "        return text.strip()",
            "",
            "def main() -> None:",
            *[f"    step_{i} = {i}" for i in range(25)],
            "    print('done')",
        ]
    )

    tests = [
        ("JSON (--compact)", sample_json, compact_json(sample_json)),
        ("Logs (--log)", sample_log, log_sniper(sample_log)),
        ("HTML (--html)", sample_html, html_to_md(sample_html)),
        ("Code (--outline)", sample_py, code_outline(sample_py)),
    ]
    print("| Mode | Before (tok) | After (tok) | Saved |")
    print("| --- | ---: | ---: | ---: |")
    tot_b = tot_a = 0
    for name, before, after in tests:
        b = estimate_tokens(before)
        a = estimate_tokens(after)
        tot_b += b
        tot_a += a
        pct = (b - a) / b * 100.0 if b else 0.0
        print(f"| {name} | {b:,} | {a:,} | -{pct:.1f}% |")
    tot_pct = (tot_b - tot_a) / tot_b * 100.0 if tot_b else 0.0
    print(f"| **TOTAL** | **{tot_b:,}** | **{tot_a:,}** | **-{tot_pct:.1f}%** |")


def main() -> int:
    parser = argparse.ArgumentParser(description="token-diet-ai — Compress inputs, mask secrets, cache locally, track savings.")
    parser.add_argument("file", nargs="?", help="Input file path (reads stdin if omitted)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--compact", action="store_true", help="Compact JSON (strip nulls/empties/zeros)")
    mode.add_argument("--log", action="store_true", help="Log Sniper (dedupe & extract errors/warnings)")
    mode.add_argument("--outline", action="store_true", help="Extract code outline (imports/classes/defs)")
    mode.add_argument("--diff", action="store_true", help="Keep only unified diff headers and changed lines")
    mode.add_argument("--html", action="store_true", help="Convert HTML to clean Markdown")
    mode.add_argument("--pack", action="store_true", help="Pack long text into tight context summary")
    mode.add_argument("--bench", action="store_true", help="Run built-in real benchmark")
    mode.add_argument("--stats", action="store_true", help="Show cumulative token savings ledger")
    parser.add_argument("--chunk", type=int, default=0, help="Split output into chunks of ~N tokens")
    parser.add_argument("--cache", action="store_true", help="Enable local disk cache (~/.token-diet/cache)")
    parser.add_argument("--guard", action="store_true", help="Mask API keys and secrets (Secret Guard)")
    parser.add_argument("--quiet-card", action="store_true", help="Hide savings card on stderr")
    args = parser.parse_args()

    if args.bench:
        run_benchmark()
        return 0

    if args.stats:
        ensure_state()
        if not STATS_FILE.exists():
            print("No savings recorded yet. Run with --compact, --log, --outline, --html, --diff, or --pack.")
            return 0
        s = json.loads(STATS_FILE.read_text(encoding="utf-8"))
        usd = s.get("saved_tokens", 0) / 1_000_000 * DEFAULT_USD_PER_1M
        print(
            f"Runs: {s.get('runs', 0)} | Cache hits: {s.get('cache_hits', 0)}\n"
            f"Total Before: {s.get('before_tokens', 0):,} tokens\n"
            f"Total After:  {s.get('after_tokens', 0):,} tokens\n"
            f"Total Saved:  {s.get('saved_tokens', 0):,} tokens (~${usd:.4f} est.)"
        )
        return 0

    if args.file:
        raw = Path(args.file).read_text(encoding="utf-8", errors="replace")
    elif not sys.stdin.isatty():
        raw = sys.stdin.read()
    else:
        parser.print_help()
        return 1

    # Detect mode name
    if args.compact:
        m = "compact"
    elif args.log:
        m = "log"
    elif args.outline:
        m = "outline"
    elif args.diff:
        m = "diff"
    elif args.html:
        m = "html"
    elif args.pack:
        m = "pack"
    else:
        m = "auto"

    before_tok = estimate_tokens(raw)
    secrets_redacted = 0
    if args.guard:
        raw, secrets_redacted = secret_guard(raw)

    if args.cache:
        ck = cache_key(raw, m)
        cached = cache_get(ck)
        if cached is not None:
            print(cached)
            record_savings(before_tok, estimate_tokens(cached), m, cache_hit=True)
            if not args.quiet_card:
                print(format_savings_card(before_tok, 0, m, secrets_redacted, cache_hit=True), file=sys.stderr)
            return 0
    else:
        ck = ""

    if m == "compact":
        result = compact_json(raw)
    elif m == "log":
        result = log_sniper(raw)
    elif m == "outline":
        result = code_outline(raw)
    elif m == "diff":
        result = compress_diff(raw)
    elif m == "html":
        result = html_to_md(raw)
    elif m == "pack":
        result = context_pack(raw)
    else:
        # Auto detect
        stripped = raw.lstrip()
        if stripped.startswith(("{", "[")):
            try:
                result = compact_json(raw)
                m = "auto:compact"
            except Exception:
                result = context_pack(raw)
                m = "auto:pack"
        elif "<html" in raw.lower() or "</div>" in raw.lower() or "</script>" in raw.lower():
            result = html_to_md(raw)
            m = "auto:html"
        elif stripped.startswith("diff --git") or ("\n@@ " in raw and "\n+" in raw):
            result = compress_diff(raw)
            m = "auto:diff"
        elif len(raw.splitlines()) > 40 and LOG_IMPORTANT.search(raw):
            result = log_sniper(raw)
            m = "auto:log"
        else:
            result = context_pack(raw, max_lines=20)
            m = "auto:pack"

    if args.cache and ck:
        cache_set(ck, result)

    if args.chunk > 0:
        parts = chunk_text(result, args.chunk)
        for idx, p in enumerate(parts, 1):
            print(f"=== CHUNK {idx}/{len(parts)} (~{estimate_tokens(p)} tok) ===")
            print(p.rstrip())
    else:
        print(result)

    after_tok = estimate_tokens(result)
    record_savings(before_tok, after_tok, m, cache_hit=False)
    if not args.quiet_card:
        print(format_savings_card(before_tok, after_tok, m, secrets_redacted, cache_hit=False), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
