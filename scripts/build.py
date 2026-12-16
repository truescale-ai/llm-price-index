"""Build the LLM Price Index outputs from data/llm-prices.json.

Writes:
  data/llm-prices.csv
  data/history/<edition>.json   (snapshot of this edition)
  README.md                     (GitHub page with the table)
  site/llm-price-index.html     (page for truescaleai.ai, in the site's guide layout)

Usage: python scripts/build.py            (run from the repository root)
"""
import csv, html, json, os, re, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_URL = "https://github.com/truescale-ai/llm-price-index"
PAGE_URL = "https://truescaleai.ai/llm-price-index"
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def money(v, places=None):
    if v is None:
        return "–"
    if places is None:
        places = 2 if v >= 0.1 or v == 0 else (3 if v >= 0.01 else 4)
        s = f"{v:.{places}f}"
        if places > 2:
            s = s.rstrip("0")
            if len(s.split(".")[1]) < 2:
                s = f"{v:.2f}"
    else:
        s = f"{v:,.{places}f}"
    return "$" + s


def typical_cost(m, tr):
    """Cost of 1,000 requests of the typical size, no caching."""
    return 1000 * (tr["input_tokens"] * m["input"] + tr["output_tokens"] * m["output"]) / 1_000_000


def edition_label(ed):
    y, mo = ed.split("-")
    return f"{MONTHS[int(mo) - 1]} {y}"


def long_date(d):
    y, mo, dd = d.split("-")
    return f"{int(dd)} {MONTHS[int(mo) - 1]} {y}"


def previous_edition(data):
    hist = os.path.join(ROOT, "data", "history")
    if not os.path.isdir(hist):
        return None
    eds = sorted(f[:-5] for f in os.listdir(hist) if f.endswith(".json") and f[:-5] < data["edition"])
    if not eds:
        return None
    with open(os.path.join(hist, eds[-1] + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def changes(data, prev):
    if prev is None:
        return None
    key = lambda m: (m["provider"], m["model"])
    old = {key(m): m for m in prev["models"]}
    new = {key(m): m for m in data["models"]}
    out = []
    for k, m in new.items():
        if k not in old:
            out.append(f"Added {m['provider']} {m['model']}.")
            continue
        o = old[k]
        for f, label in (("input", "input"), ("cached_input", "cached input"), ("output", "output")):
            if o.get(f) != m.get(f):
                out.append(f"{m['provider']} {m['model']}: {label} price changed from {money(o.get(f))} to {money(m.get(f))}.")
    for k, o in old.items():
        if k not in new:
            out.append(f"Removed {o['provider']} {o['model']}.")
    return out


def write_csv(data):
    with open(os.path.join(ROOT, "data", "llm-prices.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["provider", "model", "input_usd_per_1m", "cached_input_usd_per_1m",
                    "output_usd_per_1m", "usd_per_1000_typical_requests", "notes", "source", "checked"])
        tr = data["typical_request"]
        for m in data["models"]:
            w.writerow([m["provider"], m["model"], m["input"],
                        "" if m["cached_input"] is None else m["cached_input"], m["output"],
                        round(typical_cost(m, tr), 4), m["notes"], data["sources"][m["provider"]], data["checked"]])


def write_snapshot(data):
    hist = os.path.join(ROOT, "data", "history")
    os.makedirs(hist, exist_ok=True)
    with open(os.path.join(hist, data["edition"] + ".json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def write_readme(data, chg):
    tr = data["typical_request"]
    lines = [
        "# LLM Price Index",
        "",
        f"API prices for popular large language models, in US dollars per 1 million tokens. "
        f"**{edition_label(data['edition'])} edition**, checked {long_date(data['checked'])}.",
        "",
        f"The same table, with notes and a guide to reading it, is at **[truescaleai.ai/llm-price-index]({PAGE_URL})**.",
        "",
        "| Provider | Model | Input | Cached input | Output | 1,000 typical requests* | Notes |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for m in data["models"]:
        lines.append(f"| {m['provider']} | {m['model']} | {money(m['input'])} | {money(m['cached_input'])} | "
                     f"{money(m['output'])} | {money(typical_cost(m, tr), 2)} | {m['notes']} |")
    lines += [
        "",
        f"\\* A typical request here is {tr['input_tokens']:,} input tokens and {tr['output_tokens']:,} output tokens, with no caching.",
        "",
        "## What these prices are",
        "",
        data["basis"] + " Batch, off-peak, priority and regional prices are not included.",
        "",
        "Sources:",
        "",
    ]
    for p, u in data["sources"].items():
        lines.append(f"- {p}: {u}")
    lines += ["", "## Changes since the last edition", ""]
    if chg is None:
        lines.append("This is the first edition.")
    elif not chg:
        lines.append("No price changes for the models listed.")
    else:
        lines += [f"- {c}" for c in chg]
    lines += [
        "",
        "## Download",
        "",
        "- [data/llm-prices.json](data/llm-prices.json)",
        "- [data/llm-prices.csv](data/llm-prices.csv)",
        "- Past editions: [data/history](data/history)",
        "",
        "## Updates",
        "",
        "The index is checked against each provider's pricing page every month. Prices can change between editions, "
        "so check the provider's page before you rely on a number.",
        "",
        "## Licence",
        "",
        f"The data is free to use under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). "
        f"Please credit \"LLM Price Index by TrueScale AI\" with a link to {PAGE_URL}. "
        "The scripts are under the MIT licence.",
        "",
        "Found a wrong price? Open an issue with a link to the provider's pricing page.",
        "",
    ]
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def page_body(data, chg):
    tr = data["typical_request"]
    ms = data["models"]
    rows = []
    for m in ms:
        rows.append(
            f'<tr><td><b>{html.escape(m["model"])}</b><br><span class="pv">{m["provider"]}</span></td>'
            f'<td data-label="Input" class="num">{money(m["input"])}</td>'
            f'<td data-label="Cached input" class="num">{money(m["cached_input"])}</td>'
            f'<td data-label="Output" class="num">{money(m["output"])}</td>'
            f'<td data-label="1,000 typical requests" class="num">{money(typical_cost(m, tr), 2)}</td>'
            f'<td data-label="Notes">{html.escape(m["notes"]) or "–"}</td></tr>')
    table = ('<div class="tw" tabindex="0" role="region" aria-label="LLM API prices"><table class="stack">'
             '<thead><tr><th scope="col">Model</th><th scope="col">Input</th><th scope="col">Cached input</th>'
             '<th scope="col">Output</th><th scope="col">1,000 typical requests</th><th scope="col">Notes</th></tr></thead>'
             '<tbody>' + "".join(rows) + '</tbody></table></div>')
    by_cost = sorted(ms, key=lambda m: typical_cost(m, tr))
    cheap, dear = by_cost[0], by_cost[-1]
    def names(target):
        tied = [m for m in by_cost if abs(typical_cost(m, tr) - typical_cost(target, tr)) < 1e-9]
        return " and ".join(f"{html.escape(m['model'])} ({m['provider']})" for m in tied)
    ratio = typical_cost(dear, tr) / typical_cost(cheap, tr)
    out_more = sum(1 for m in ms if m["output"] > m["input"])
    ratios = sorted(m["output"] / m["input"] for m in ms if m["input"])
    med_ratio = ratios[len(ratios) // 2]
    if chg is None:
        chg_html = "<p>This is the first edition of the index. From next month, this section lists every price change.</p>"
    elif not chg:
        chg_html = "<p>No prices changed for the models listed since the last edition.</p>"
    else:
        chg_html = "<ul>" + "".join(f"<li>{html.escape(c)}</li>" for c in chg) + "</ul>"
    src = "".join(f'<li>{p}: <a href="{u}" rel="nofollow">{html.escape(u.split("//")[1].split("/")[0])}</a></li>'
                  for p, u in data["sources"].items())
    ed = edition_label(data["edition"])
    return f"""<section id="prices"><h2>LLM API prices, {ed}</h2><p>Prices are in US dollars per 1 million tokens, at each provider’s standard rate. The last column shows what 1,000 typical requests cost: {tr['input_tokens']:,} input tokens and {tr['output_tokens']:,} output tokens each, with no caching.</p>{table}<p>Checked against each provider’s official pricing page on {long_date(data['checked'])}. Prices change, so confirm with the provider before you rely on a number.</p></section>
<section id="at-a-glance"><h2>At a glance</h2><ul><li><b>Lowest cost here:</b> {names(cheap)}, at {money(typical_cost(cheap, tr), 2)} for 1,000 typical requests.</li><li><b>Highest cost here:</b> {names(dear)}, at {money(typical_cost(dear, tr), 2)} for the same work.</li><li><b>The gap:</b> the same 1,000 requests cost about {ratio:,.0f} times more on the most expensive model than on the cheapest.</li><li><b>Output costs more than input</b> for {out_more} of the {len(ms)} models listed, typically about {med_ratio:,.0f} times more. Long answers raise the bill quickly.</li></ul><p>The cheapest model is not always the cheapest choice. A model that gets the answer right first time can cost less overall than a cheaper one that needs retries or human rework.</p></section>
<section id="changes"><h2>What changed this month</h2>{chg_html}</section>
<section id="how-to-read"><h2>How to read the table</h2><ul><li><b>Input</b> is what you send to the model: your instructions, the question and any documents.</li><li><b>Cached input</b> is input the provider has stored from an earlier request, such as a long set of instructions you send every time. It is billed at a much lower rate.</li><li><b>Output</b> is what the model writes back. Some providers count the model’s hidden “thinking” as output too.</li><li><b>A token</b> is a small piece of text, roughly three quarters of an English word.</li></ul><p>To estimate your own cost, use the <a href="/llm-api-cost-calculator">AI cost calculator for LLM APIs</a> with the prices above.</p></section>
<section id="not-included"><h2>What is not included</h2><ul><li>Batch prices, which are often half the standard rate for work that can wait.</li><li>Off-peak, priority and fast-mode prices.</li><li>Extra charges for very long prompts, noted in the table where they apply.</li><li>Regional or data-residency surcharges, usually about 10%.</li><li>Prices through cloud marketplaces, which can differ from the provider’s own.</li><li>Image, audio, embedding and fine-tuning prices.</li></ul></section>
<section id="download"><h2>Download the data</h2><p>The full table is free to use, as <a href="{REPO_URL}/blob/main/data/llm-prices.csv">CSV</a> or <a href="{REPO_URL}/blob/main/data/llm-prices.json">JSON</a>, with past editions, on <a href="{REPO_URL}">GitHub</a>. It is shared under the CC BY 4.0 licence: please credit “LLM Price Index by TrueScale AI” with a link to this page.</p></section>
<section id="method"><h2>How the index is made</h2><p>Each month we read the official pricing page of every provider listed and copy the standard price for its current main models. We list each provider’s main models at different price levels, not every version. A model is added when it becomes generally available and removed when the provider retires it.</p><p>Sources checked for this edition:</p><ul>{src}</ul><p>Found a price that looks wrong? Email <a href="mailto:hello@truescaleai.ai">hello@truescaleai.ai</a> or open an issue on GitHub with a link to the provider’s page.</p></section>
<section id="common-questions"><h2>Common questions</h2><h3 class="sp">Which LLM is the cheapest?</h3><p>In this edition, {names(cheap)} has the lowest cost for a typical request. Small models from most providers cost well under $1 for 1,000 typical requests. The right choice depends on whether the model is good enough for your task.</p><h3 class="sp">Why is output more expensive than input?</h3><p>Writing each new token takes more computing work than reading the input, so providers charge more for it.</p><h3 class="sp">How often do LLM prices change?</h3><p>Often. New models usually launch at new prices, older models are retired, and providers sometimes cut or raise prices. That is why the index is checked every month.</p><h3 class="sp">How do I cut my LLM costs?</h3><p>Send fewer tokens, cache instructions you repeat, use batch processing for work that can wait, and use smaller models for simple tasks. See the <a href="/token-optimization">token optimization guide</a> and the <a href="/ai-cost">AI cost guide</a>.</p></section>
<section id="about-this-guide"><h2>About this index</h2><p>This is general information, not financial advice. Prices are copied from public pricing pages and may contain mistakes or change without notice. TrueScale AI is not affiliated with any provider listed.</p></section>
"""


def dataset_jsonld(data):
    provs = list(data["sources"])
    prov_text = ", ".join(provs[:-1]) + " and " + provs[-1]
    tr = data["typical_request"]
    raw = REPO_URL.replace("https://github.com/", "https://raw.githubusercontent.com/") + "/main/data/llm-prices."
    ds = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": "LLM Price Index",
        "description": (f"Standard pay-as-you-go API prices for {len(data['models'])} large language models from {prov_text}, "
                        "in US dollars per 1 million input, cached input and output tokens, with the cost of 1,000 typical requests "
                        f"({tr['input_tokens']:,} input and {tr['output_tokens']:,} output tokens each). "
                        "Copied from each provider's official pricing page and checked monthly."),
        "url": PAGE_URL,
        "sameAs": REPO_URL,
        "keywords": ["LLM pricing", "LLM API cost", "AI model prices", "token pricing", "prompt caching"],
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "isAccessibleForFree": True,
        "creator": {"@type": "Organization", "name": "TrueScale AI", "url": "https://truescaleai.ai/"},
        "version": data["edition"],
        "dateModified": data["checked"],
        "temporalCoverage": data["edition"],
        "variableMeasured": ["Input price (USD per 1M tokens)", "Cached input price (USD per 1M tokens)",
                             "Output price (USD per 1M tokens)", "Cost of 1,000 typical requests (USD)"],
        "distribution": [
            {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": raw + "csv"},
            {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": raw + "json"},
        ],
    }
    body = json.dumps(ds, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{body}</script>'


def write_page(data, chg):
    tpl_path = os.path.join(ROOT, "templates", "llm-price-index-shell.html")
    with open(tpl_path, encoding="utf-8") as fh:
        t = fh.read()
    ed = edition_label(data["edition"])
    short_ed = date(*map(int, data["edition"].split("-")), 1).strftime("%b %Y")
    title = f"LLM API Pricing, {short_ed}: {len(data['models'])} Models Compared | TrueScale AI"
    desc = f"Compare API prices for {len(data['models'])} popular LLMs from {len(data['sources'])} providers, per million tokens, checked monthly against official pricing pages."
    h1 = f"LLM price index: AI model API prices, {ed}"
    lead = ("Standard API prices for popular large language models, side by side, in US dollars per million tokens. "
            "Checked every month against each provider’s official pricing page.")
    assert len(title) <= 60 and len(desc) <= 155, (len(title), len(desc))
    old_title = re.search(r"<title>([^<]*)</title>", t).group(1)
    old_desc = re.search(r'name="description" content="([^"]*)"', t).group(1)
    t = t.replace(old_title, title).replace(old_desc, desc)
    t = t.replace("https://truescaleai.ai/ai-spend-governance", PAGE_URL)
    old_h = re.search(r'"headline":"([^"]*)"', t).group(1)
    t = t.replace(f'"name":"{old_h}"', f'"name":"{h1}"').replace(f'"headline":"{old_h}"', f'"headline":"{h1}"')
    t = re.sub(r'"datePublished":"[^"]*","dateModified":"[^"]*"',
               f'"datePublished":"2026-12-15T12:00:00+00:00","dateModified":"{data["checked"]}T12:00:00+00:00"', t)  # noon UTC: same calendar date in every zone
    t = re.sub(r'"name":"[^"]*","item":"' + re.escape(PAGE_URL) + '"', f'"name":"LLM price index","item":"{PAGE_URL}"', t)
    t = re.sub(r"<h1>[^<]*</h1>", f"<h1>{h1}</h1>", t, count=1)
    t = re.sub(r'(<p class="ld">)[^<]*(</p>)', lambda m: m.group(1) + lead + m.group(2), t, count=1)
    t = re.sub(r'<p class="eb">[^<]*</p>', '<p class="eb">Data</p>', t, count=1)
    t = re.sub(r"Updated \d+ \w+ \d{4}", f"Updated {long_date(data['checked'])}", t)
    body = page_body(data, chg)
    ids = re.findall(r'<section id="([^"]+)"><h2>([^<]+)</h2>', body)
    toc = "<ol>" + "".join(f'<li><a href="#{i}">{h}</a></li>' for i, h in ids) + "</ol>"
    t = re.sub(r'(<nav class="toc" aria-label="On this page"><b>On this page</b>)<ol>.*?</ol>', lambda m: m.group(1) + toc, t, count=1, flags=re.S)
    t = re.sub(r'(<article class="art">).*?(</article>)', lambda m: m.group(1) + "\n\n" + body + m.group(2), t, count=1, flags=re.S)
    t = re.sub(r"<h2>Have a question about [^<]*</h2>", "<h2>Have a question about AI model costs?</h2>", t)
    t = re.sub(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"Dataset".*?</script>\n?', "", t, flags=re.S)
    t = t.replace("</head>", dataset_jsonld(data) + "\n</head>", 1)
    extra = ".pv{font-size:13.5px;color:var(--mute)}.art .tw table.stack td.num{white-space:nowrap}"
    if extra not in t:
        t = t.replace("</style>", extra + "</style>", 1)
    os.makedirs(os.path.join(ROOT, "site"), exist_ok=True)
    with open(os.path.join(ROOT, "site", "llm-price-index.html"), "w", encoding="utf-8") as fh:
        fh.write(t)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    with open(os.path.join(ROOT, "data", "llm-prices.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    for m in data["models"]:
        assert m["provider"] in data["sources"], m
        for f in ("input", "output"):
            assert isinstance(m[f], (int, float)) and m[f] >= 0, m
    prev = previous_edition(data)
    chg = changes(data, prev)
    write_csv(data)
    write_snapshot(data)
    write_readme(data, chg)
    write_page(data, chg)
    print(f"Built edition {data['edition']}: {len(data['models'])} models; changes: {chg}")


if __name__ == "__main__":
    main()
