#!/usr/bin/env python3
"""Fetch live AI model pricing from 666 AI catalog/shelf.json and regenerate PRICES.md and README.md."""

from __future__ import annotations

import datetime
import json
import os
import urllib.request
from collections import defaultdict

CATALOG_URL = "https://www.666gogogo.com/catalog/shelf.json"
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CAT_LABELS = {
    "chat": "Chat & Reasoning",
    "image": "Image Generation",
    "video": "Video Generation",
    "audio": "Text-to-Speech (TTS)",
    "stt": "Speech-to-Text (STT)",
    "embedding": "Embeddings",
    "rerank": "Rerank",
    "music": "Music Generation",
    "ocr": "OCR / Document Parsing",
}

CAT_ORDER = ["chat", "image", "video", "audio", "stt", "embedding", "rerank", "music", "ocr"]

FLAGSHIP_IDS = [
    "openai/gpt-6-luna",
    "deepseek/deepseek-v4.1-flash-1017",
    "anthropic/claude-sonnet-5-5",
    "gemini-3.7-flash",
    "MiniMaxAI/MiniMax-M3",
    "black-forest-labs/FLUX.2-flex",
    "google/veo-3.1-lite",
]


def fmt_usd(val: float | int | None) -> str:
    if val is None:
        return "—"
    v = float(val)
    if v == 0:
        return "$0"
    if v >= 1:
        return f"${v:.4f}".rstrip("0").rstrip(".")
    return f"${v:.6f}".rstrip("0").rstrip(".")


def format_price(m: dict) -> tuple[str, bool]:
    """Return (formatted price string, has_valid_price)."""
    if m.get("free") or m.get("免费"):
        return "Free", True

    unit = str(m.get("unit") or "").strip().lower()
    if unit == "token":
        pin, pout = m.get("in"), m.get("out")
        if pin is not None and pout is not None:
            return f"{fmt_usd(pin)} in / {fmt_usd(pout)} out (per 1M tokens)", True
        if pin is not None:
            return f"{fmt_usd(pin)} / 1M tokens", True
    elif unit == "char":
        pin = m.get("in")
        if pin is not None:
            return f"{fmt_usd(pin)} per 1M chars", True
    elif unit == "img":
        call = m.get("call")
        if call is not None:
            return f"{fmt_usd(call)} / image", True
    elif unit == "sec":
        s_from, s_to, s_val = m.get("sec_from"), m.get("sec_to"), m.get("sec")
        if s_from is not None and s_to is not None and float(s_from) != float(s_to):
            return f"{fmt_usd(s_from)}–{fmt_usd(s_to)} / sec", True
        if s_val is not None:
            return f"{fmt_usd(s_val)} / sec", True
    elif unit == "min":
        mv = m.get("min")
        if mv is not None:
            return f"{fmt_usd(mv)} / min", True
    elif unit == "page":
        pv = m.get("page")
        if pv is not None:
            return f"{fmt_usd(pv)} / page", True
    elif unit == "call":
        call = m.get("call")
        if call is not None:
            return f"{fmt_usd(call)} / call", True

    if m.get("in") is not None and m.get("out") is not None:
        return f"{fmt_usd(m['in'])} in / {fmt_usd(m['out'])} out", True
    if m.get("call") is not None:
        return f"{fmt_usd(m['call'])} / call", True
    if m.get("sec") is not None:
        return f"{fmt_usd(m['sec'])} / sec", True
    return "Unavailable", False


def fmt_ctx(ctx: int | None) -> str:
    if not ctx:
        return "—"
    if ctx >= 1000:
        k = ctx / 1000.0
        return f"{int(k)}K" if k.is_integer() else f"{k:.1f}K"
    return str(ctx)


def fetch_catalog() -> dict:
    req = urllib.request.Request(
        CATALOG_URL,
        headers={"User-Agent": "ai-model-live-prices-bot/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_prices_md(models: list[dict], updated_at: str) -> tuple[str, int]:
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for m in models:
        c = str(m.get("cat") or "other").strip().lower()
        by_cat[c].append(m)

    cats = [c for c in CAT_ORDER if c in by_cat] + sorted(c for c in by_cat if c not in CAT_ORDER)
    missing = 0

    lines = [
        f"# Full AI Model Live Prices ({len(models)} Models)",
        "",
        f"- **Catalog Snapshot**: `{updated_at}` (auto-refreshed every 6 hours)",
        "- **Source Feed**: [`catalog/shelf.json`](https://www.666gogogo.com/catalog/shelf.json)",
        "- **Interactive Filter & Search**: [Live Model Pricing Tool](https://www.666gogogo.com/en/tools/ai-api-prices.html?utm_source=github&utm_medium=prices)",
        "- **Hong Kong Live Access Notes**: [HK Real-Time Test & Card Support](https://www.666gogogo.com/hk/hong-kong-ai-live-test.html?utm_source=github&utm_medium=prices)",
        "",
        "## Category Index",
        "",
    ]
    for c in cats:
        label = CAT_LABELS.get(c, c.title())
        anchor = label.lower().replace(" ", "-").replace("(", "").replace(")", "").replace("&", "").replace("/", "")
        anchor = "-".join(part for part in anchor.split("-") if part)
        lines.append(f"- [{label}](#{anchor}) ({len(by_cat[c])})")

    for c in cats:
        label = CAT_LABELS.get(c, c.title())
        lines.extend(
            [
                "",
                f"## {label}",
                "",
                "| Model ID | Name | Vendor | Context | Live Price (USD) |",
                "|---|---|---|---:|---|",
            ]
        )
        for m in sorted(by_cat[c], key=lambda x: str(x.get("id") or "").lower()):
            mid = str(m.get("id") or "").replace("|", "\\|")
            name = str(m.get("name") or mid).replace("|", "\\|")
            vendor = str(m.get("vendor") or "—").replace("|", "\\|")
            ctx = fmt_ctx(m.get("ctx"))
            price_str, ok = format_price(m)
            if not ok:
                missing += 1
            lines.append(f"| `{mid}` | {name} | {vendor} | {ctx} | {price_str} |")

    lines.append("")
    return "\n".join(lines), missing


def build_readme_md(models: list[dict], updated_at: str) -> str:
    by_id = {str(m.get("id")): m for m in models}
    snapshot_rows = []
    for mid in FLAGSHIP_IDS:
        m = by_id.get(mid)
        if not m:
            continue
        price_str, _ = format_price(m)
        cat = CAT_LABELS.get(str(m.get("cat") or "").lower(), str(m.get("cat") or ""))
        snapshot_rows.append(f"| `{mid}` | {cat} | {price_str} |")

    if not snapshot_rows:
        for m in models[:8]:
            price_str, _ = format_price(m)
            cat = CAT_LABELS.get(str(m.get("cat") or "").lower(), str(m.get("cat") or ""))
            snapshot_rows.append(f"| `{m.get('id')}` | {cat} | {price_str} |")

    counts: dict[str, int] = defaultdict(int)
    for m in models:
        counts[str(m.get("cat") or "other").lower()] += 1
    cat_summary = ", ".join(
        f"{CAT_LABELS.get(c, c)}: {counts[c]}"
        for c in CAT_ORDER
        if counts.get(c)
    )

    rows_text = "\n".join(snapshot_rows)
    return f"""# AI Model Live Prices ({len(models)}+ Models, Updated Every 6 Hours)

An open, automatically refreshed price tracker covering **{len(models)} live AI models** across LLMs, image generation, video generation, text-to-speech, speech-to-text, embeddings, rerankers, music, and OCR.

- **Latest Catalog Snapshot**: `{updated_at}`
- **Coverage Breakdown**: {cat_summary}
- **Full Price Table**: [`PRICES.md`](./PRICES.md)
- **Interactive Filter & Search UI**: [666 AI Live Pricing Tool](https://www.666gogogo.com/en/tools/ai-api-prices.html?utm_source=github&utm_medium=repo)
- **AI API Cost Calculator (Pay-As-You-Go vs $20/mo Plans)**: [Compare Monthly Spend in USD / INR / BRL / IDR / HKD](https://www.666gogogo.com/en/tools/ai-cost-calculator.html?utm_source=github&utm_medium=repo)
- **Head-to-Head Model Comparisons (Live Price & 7-Day Probe Speed)**: [Model vs Model Directory](https://www.666gogogo.com/en/compare/?utm_source=github&utm_medium=repo)

## Selected Live Prices Snapshot

| Model ID | Category | Live Pay-As-You-Go Price (USD) |
|---|---|---|
{rows_text}

> View all {len(models)} models in [`PRICES.md`](./PRICES.md) or browse the live catalog at [666gogogo.com/models.html](https://www.666gogogo.com/models.html?utm_source=github&utm_medium=repo).

## Related Guides & Real-Time Access Notes

- **Pay-As-You-Go vs Subscription & Aggregators**: [666 AI vs OpenRouter](https://www.666gogogo.com/en/dev/openrouter-alternative.html?utm_source=github&utm_medium=repo) · [ChatGPT Plus Pay-As-You-Go Comparison](https://www.666gogogo.com/en/dev/chatgpt-plus-pay-as-you-go.html?utm_source=github&utm_medium=repo)
- **Regional Pay-As-You-Go Guides**: [India Pay-As-You-Go AI Guide](https://www.666gogogo.com/en/dev/pay-as-you-go-ai-india.html?utm_source=github&utm_medium=repo) · [Brazil Pay-As-You-Go AI Guide](https://www.666gogogo.com/en/dev/pay-as-you-go-ai-brazil.html?utm_source=github&utm_medium=repo) · [Hong Kong Live Test & Pricing](https://www.666gogogo.com/hk/hong-kong-ai-live-test.html?utm_source=github&utm_medium=repo) · [Poe Alternative in Hong Kong](https://www.666gogogo.com/en/dev/poe-alternative-hong-kong.html?utm_source=github&utm_medium=repo) · [Indonesia Pay-As-You-Go Guide](https://www.666gogogo.com/en/dev/pay-as-you-go-ai-indonesia.html?utm_source=github&utm_medium=repo) · [OpenAI Card Declined Fix](https://www.666gogogo.com/en/dev/openai-billing-card-declined-fix.html?utm_source=github&utm_medium=repo)
- **Developer Quickstart & OpenAI-Compatible Usage**: [API Documentation](https://www.666gogogo.com/docs.html?utm_source=github&utm_medium=repo) (sign in to copy account endpoint and API key from the dashboard)

## How Automated Updates Work

A GitHub Actions workflow (`.github/workflows/update.yml`) runs every 6 hours (`15 */6 * * *`), fetches the public machine-readable feed [`https://www.666gogogo.com/catalog/shelf.json`](https://www.666gogogo.com/catalog/shelf.json), normalizes token/image/video/audio/OCR unit pricing, and updates `PRICES.md` and `README.md` when changes occur.

```bash
python3 scripts/update_prices.py
```

## License

[MIT](./LICENSE)
"""


def main() -> int:
    data = fetch_catalog()
    models = data.get("全部") or data.get("models") or []
    if not models:
        raise RuntimeError("No models found in catalog/shelf.json")
    updated_at = str(
        data.get("updated_at")
        or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    )

    prices_md, missing = build_prices_md(models, updated_at)
    readme_md = build_readme_md(models, updated_at)

    with open(os.path.join(ROOT_DIR, "PRICES.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(prices_md)
    with open(os.path.join(ROOT_DIR, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(readme_md)

    print(f"Updated {len(models)} models (updated_at={updated_at}, missing_price={missing})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
