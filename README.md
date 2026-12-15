# LLM Price Index

API prices for popular large language models, in US dollars per 1 million tokens. **December 2026 edition**, checked 15 December 2026.

The same table, with notes and a guide to reading it, is at **[truescaleai.ai/llm-price-index](https://truescaleai.ai/llm-price-index)**.

| Provider | Model | Input | Cached input | Output | 1,000 typical requests* | Notes |
|---|---|---:|---:|---:|---:|---|
| OpenAI | gpt-6.3-astra | $8.00 | $0.40 | $40.00 | $32.00 | Higher price above 272K input tokens |
| OpenAI | gpt-6.2-sol | $2.00 | $0.10 | $10.00 | $8.00 | Higher price above 272K input tokens |
| OpenAI | gpt-6.1-terra | $1.00 | $0.05 | $5.00 | $4.00 | Higher price above 272K input tokens |
| OpenAI | gpt-6-luna | $0.10 | $0.01 | $0.50 | $0.40 | Higher price above 272K input tokens |
| OpenAI | gpt-5.5 | $5.00 | $0.50 | $30.00 | $22.00 | Higher price above 272K input tokens |
| OpenAI | gpt-5.4-mini | $0.75 | $0.075 | $4.50 | $3.30 |  |
| OpenAI | gpt-5.4-nano | $0.20 | $0.02 | $1.25 | $0.90 |  |
| Anthropic | Claude Fable 5.2 | $8.00 | $0.20 | $40.00 | $32.00 | 1M-token context at standard price |
| Anthropic | Claude Opus 5.5 | $4.00 | $0.20 | $20.00 | $16.00 | 1M-token context at standard price |
| Anthropic | Claude Sonnet 5.5 | $2.00 | $0.10 | $10.00 | $8.00 | 1M-token context at standard price |
| Anthropic | Claude Haiku 5.5 | $0.10 | $0.01 | $0.50 | $0.40 | Prompts up to 100K tokens; higher price above that |
| Anthropic | Claude Haiku 4.5 | $1.00 | $0.10 | $5.00 | $4.00 |  |
| Google | gemini-4-carbon | $4.00 | $0.20 | $20.00 | $16.00 | Output price includes thinking tokens |
| Google | gemini-4-neon | $3.00 | $0.15 | $15.00 | $12.00 |  |
| Google | gemini-4-hydrogen | $1.50 | $0.075 | $7.50 | $6.00 |  |
| Google | gemini-3.8-flash | $0.75 | $0.075 | $3.75 | $3.00 | Rises to $1.50 input, $0.15 cached input and $7.50 output on 1 January 2027 |
| Mistral | Mistral Large 4 | $0.70 | $0.07 | $2.10 | $2.24 |  |
| Mistral | Magistral Medium | $2.00 | – | $5.00 | $6.00 |  |
| Mistral | Mistral Small 4 | $0.15 | – | $0.60 | $0.54 |  |
| Mistral | Ministral 3 (8B) | $0.15 | – | $0.15 | $0.36 |  |
| DeepSeek | deepseek-v4-pro | $1.32 | $0.044 | $3.96 | $4.22 | Half price at off-peak hours |
| DeepSeek | deepseek-flash | $0.30 | $0.006 | $1.20 | $1.08 | Half price at off-peak hours |
| xAI | grok-4.7 | $2.00 | $0.50 | $6.00 | $6.40 | Double price for prompts of 200K tokens or more |
| xAI | grok-4.3 | $1.25 | $0.20 | $2.50 | $3.50 | Double price for prompts of 200K tokens or more |

\* A typical request here is 2,000 input tokens and 400 output tokens, with no caching.

## What these prices are

Standard pay-as-you-go API price, shortest context tier, no batch or off-peak discount. Copied from each provider's official pricing page on the date checked. Batch, off-peak, priority and regional prices are not included.

Sources:

- OpenAI: https://developers.openai.com/api/docs/pricing
- Anthropic: https://platform.claude.com/docs/en/about-claude/pricing
- Google: https://aistudio.google.com/docs/pricing
- Mistral: https://docs.mistral.ai/inference/pricing
- DeepSeek: https://api-docs.deepseek.com/quick_start/pricing
- xAI: https://docs.grok.com/docs/models

## Changes since the last edition

This is the first edition.

## Download

- [data/llm-prices.json](data/llm-prices.json)
- [data/llm-prices.csv](data/llm-prices.csv)
- Past editions: [data/history](data/history)

## Updates

The index is checked against each provider's pricing page every month. Prices can change between editions, so check the provider's page before you rely on a number.

## Licence

The data is free to use under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please credit "LLM Price Index by TrueScale AI" with a link to https://truescaleai.ai/llm-price-index. The scripts are under the MIT licence.

Found a wrong price? Open an issue with a link to the provider's pricing page.
