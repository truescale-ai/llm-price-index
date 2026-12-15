# Maintaining the index

## Every month (first working day)

1. Open each provider's pricing page listed under `sources` in `data/llm-prices.json`.
2. For every model in the file, copy the **standard** price: pay-as-you-go, shortest context tier, no batch, off-peak, priority or regional price. Use the page itself, never a third-party list.
3. Add a provider's new generally available main model, and remove models the provider has retired. Keep each provider to its main models at different price levels.
4. Update `edition` (YYYY-MM) and `checked` (YYYY-MM-DD).
5. Run `python scripts/build.py`. It rebuilds the CSV, README, page and the history snapshot, and lists what changed since the last edition.
6. Commit and push.

## Weekly

`.github/workflows/weekly-check.yml` compares the index with LiteLLM's open price file and opens an issue labelled `price-check` if a listed model's price looks different. LiteLLM can be wrong or late, so confirm on the provider's page first. If the provider's page confirms the index, add a `litellm_known_diff` note to that model.
