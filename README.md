# AI Model Live Prices (296+ Models, Updated Every 6 Hours)

An open, automatically refreshed price tracker covering **296 live AI models** across LLMs, image generation, video generation, text-to-speech, speech-to-text, embeddings, rerankers, music, and OCR.

- **Latest Catalog Snapshot**: `2026-12-14 10:41`
- **Coverage Breakdown**: Chat & Reasoning: 123, Image Generation: 25, Video Generation: 71, Text-to-Speech (TTS): 24, Speech-to-Text (STT): 17, Embeddings: 9, Rerank: 16, Music Generation: 5, OCR / Document Parsing: 6
- **Full Price Table**: [`PRICES.md`](./PRICES.md)
- **Interactive Filter & Search UI**: [666 AI Live Pricing Tool](https://www.666gogogo.com/en/tools/ai-api-prices.html?utm_source=github&utm_medium=repo)
- **AI API Cost Calculator (Pay-As-You-Go vs $20/mo Plans)**: [Compare Monthly Spend in USD / INR / BRL / IDR / HKD](https://www.666gogogo.com/en/tools/ai-cost-calculator.html?utm_source=github&utm_medium=repo)
- **Head-to-Head Model Comparisons (Live Price & 7-Day Probe Speed)**: [Model vs Model Directory](https://www.666gogogo.com/en/compare/?utm_source=github&utm_medium=repo)

## Selected Live Prices Snapshot

| Model ID | Category | Live Pay-As-You-Go Price (USD) |
|---|---|---|
| `openai/gpt-6-luna` | Chat & Reasoning | $0.135 in / $0.675 out (per 1M tokens) |
| `deepseek/deepseek-v4.1-flash-1017` | Chat & Reasoning | $0.108 in / $0.351 out (per 1M tokens) |
| `anthropic/claude-sonnet-5-5` | Chat & Reasoning | $2.7 in / $13.5 out (per 1M tokens) |
| `gemini-3.7-flash` | Chat & Reasoning | $0.9113 in / $4.5563 out (per 1M tokens) |
| `MiniMaxAI/MiniMax-M3` | Chat & Reasoning | $0.378 in / $1.485 out (per 1M tokens) |
| `black-forest-labs/FLUX.2-flex` | Image Generation | $0.0405 / image |
| `google/veo-3.1-lite` | Video Generation | $0.0675–$0.108 / sec |

> View all 296 models in [`PRICES.md`](./PRICES.md) or browse the live catalog at [666gogogo.com/models.html](https://www.666gogogo.com/models.html?utm_source=github&utm_medium=repo).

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
