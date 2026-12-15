"""Compare the index with LiteLLM's open price file and report differences.

This is an early-warning check only. LiteLLM's file is community-maintained and can be
wrong or late, so every flagged change must be confirmed on the provider's own pricing
page before the index is updated.

Usage: python scripts/check_changes.py [--json]   Exit code 1 if differences are found.
"""
import json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    with open(os.path.join(ROOT, "data", "llm-prices.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    req = urllib.request.Request(URL, headers={"User-Agent": "llm-price-index-check"})
    with urllib.request.urlopen(req, timeout=60) as r:
        ref = json.load(r)
    diffs = []
    for m in data["models"]:
        if m.get("litellm_known_diff"):
            continue  # confirmed on the provider's page; see the note in the data file
        k = m.get("litellm_key")
        v = ref.get(k) if k else None
        if not isinstance(v, dict):
            diffs.append(f"{m['provider']} {m['model']}: not found in LiteLLM under '{k}' (possibly renamed or retired)")
            continue
        for ours, theirs in (("input", "input_cost_per_token"), ("output", "output_cost_per_token"),
                             ("cached_input", "cache_read_input_token_cost")):
            t = v.get(theirs)
            if t is None or m.get(ours) is None:
                continue
            t = round(t * 1_000_000, 6)
            if abs(t - m[ours]) > 1e-9:
                diffs.append(f"{m['provider']} {m['model']}: {ours} is ${m[ours]} in the index, ${t} in LiteLLM")
    if "--json" in sys.argv:
        print(json.dumps(diffs, indent=2))
    else:
        print("\n".join(diffs) if diffs else "No differences from LiteLLM for the models listed.")
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main())
