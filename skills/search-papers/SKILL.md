---
name: search-papers
description: Search arXiv for academic papers and save results. Use when the user says "search papers", "find papers", "arxiv search", "搜索论文", "找论文", or wants to discover papers on a topic within a research domain.
argument-hint: <domain-name> "<search-query>" [--max N] [--download]
allowed-tools: Bash(*), Read, Write
---

# Search Papers — arXiv Paper Discovery

Domain: **$ARGUMENTS** (first token)  
Query:  **$ARGUMENTS** (remaining text in quotes)

## Constants

- **WORKSPACE** — Default: `workspace/`. Override with `AUTO_RESEARCH_WORKSPACE`.
- **MAX_RESULTS = 10** — Default number of results. Override with `--max N`.
- **DOWNLOAD_PDF = false** — Download PDFs when `--download` flag is present.

> Override examples:
> - `/search-papers machine_learning "attention mechanism" --max 20`
> - `/search-papers nlp "BERT" --download`
> - `/search-papers machine_learning "survey" --max 5`

## Workflow

### Step 1: Parse Arguments

Parse `$ARGUMENTS`:

- **Domain**: first whitespace-delimited token (e.g. `machine_learning`)
- **Query**: text inside the first pair of double quotes, or everything after the domain if no quotes
- **`--max N`**: set MAX_RESULTS to N
- **`--download`**: set DOWNLOAD_PDF to true

Resolve papers directory:

```bash
WORKSPACE="${AUTO_RESEARCH_WORKSPACE:-workspace}"
PAPERS_DIR="$WORKSPACE/DOMAIN/papers"
```

If `$PAPERS_DIR` does not exist, stop and print:

> ❌ Papers directory not found: `PAPERS_DIR`  
> Run `/init-domain DOMAIN` first.

### Step 2: Search arXiv

Run an inline Python search (no external dependencies required):

```bash
python3 - <<'PYEOF'
import json, sys, urllib.parse, urllib.request, xml.etree.ElementTree as ET

QUERY   = "SEARCH_QUERY"
MAX     = MAX_RESULTS
NS      = "http://www.w3.org/2005/Atom"
q       = urllib.parse.quote(QUERY)
url     = (f"https://export.arxiv.org/api/query"
           f"?search_query=all:{q}&start=0&max_results={MAX}"
           f"&sortBy=relevance&sortOrder=descending")
try:
    with urllib.request.urlopen(url, timeout=30) as r:
        root = ET.fromstring(r.read())
except Exception as e:
    print(json.dumps({"error": str(e)}))
    sys.exit(1)

papers = []
for entry in root.findall(f"{{{NS}}}entry"):
    aid   = entry.findtext(f"{{{NS}}}id","").split("/abs/")[-1].split("v")[0]
    title = (entry.findtext(f"{{{NS}}}title","") or "").strip().replace("\n"," ")
    abstr = (entry.findtext(f"{{{NS}}}summary","") or "").strip().replace("\n"," ")
    auths = [a.findtext(f"{{{NS}}}name","") for a in entry.findall(f"{{{NS}}}author")]
    pub   = entry.findtext(f"{{{NS}}}published","")[:10]
    cats  = [c.get("term","") for c in entry.findall(f"{{{NS}}}category")]
    papers.append({"id":aid,"title":title,"authors":auths,"abstract":abstr,
                   "published":pub,"categories":cats,
                   "pdf_url":f"https://arxiv.org/pdf/{aid}.pdf",
                   "abs_url":f"https://arxiv.org/abs/{aid}"})

print(json.dumps(papers, ensure_ascii=False, indent=2))
PYEOF
```

### Step 3: Save Metadata

For each paper returned, save a JSON file to `$PAPERS_DIR/`:

```bash
python3 - <<'PYEOF'
import json, os, re, datetime

papers = PAPERS_JSON_FROM_STEP_2
papers_dir = "PAPERS_DIR"
timestamp  = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
safe_query = re.sub(r"[^a-zA-Z0-9_\-]", "_", "SEARCH_QUERY")[:40]

# Save individual metadata files
for p in papers:
    safe_id = re.sub(r"[^a-zA-Z0-9_\-.]", "_", p["id"])
    path = os.path.join(papers_dir, f"{safe_id}.json")
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(p, f, ensure_ascii=False, indent=2)

# Save combined search index
index_path = os.path.join(papers_dir, f"search_{safe_query}_{timestamp}.json")
with open(index_path, "w", encoding="utf-8") as f:
    json.dump({"query": "SEARCH_QUERY", "timestamp": timestamp, "results": papers},
              f, ensure_ascii=False, indent=2)

print(f"Saved {len(papers)} papers to {papers_dir}")
PYEOF
```

### Step 4: (Optional) Download PDFs

When `DOWNLOAD_PDF` is true, for each paper:

```bash
python3 - <<'PYEOF'
import os, sys, urllib.request

papers_dir = "PAPERS_DIR"
for arxiv_id in ARXIV_IDS:
    out = os.path.join(papers_dir, f"{arxiv_id}.pdf")
    if os.path.exists(out):
        print(f"  Already exists: {out}")
        continue
    req = urllib.request.Request(
        f"https://arxiv.org/pdf/{arxiv_id}.pdf",
        headers={"User-Agent": "auto-research-skill/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        if len(data) < 10_000:
            print(f"  ⚠ Skipped {arxiv_id}: response too small ({len(data)} bytes)")
            continue
        with open(out, "wb") as f:
            f.write(data)
        print(f"  📄 Downloaded: {out} ({len(data)//1024} KB)")
    except Exception as e:
        print(f"  ⚠ Failed to download {arxiv_id}: {e}")
PYEOF
```

### Step 5: Print Results Table

Display results as a Markdown table:

```
Found N papers for query: "SEARCH_QUERY"
Saved to: PAPERS_DIR

| # | arXiv ID    | Title                        | Authors         | Date       | Category |
|---|-------------|------------------------------|-----------------|------------|----------|
| 1 | 2301.07041  | Attention Is All You Need    | Vaswani et al.  | 2017-06-12 | cs.LG    |
| 2 | ...         | ...                          | ...             | ...        | ...      |
```

Truncate titles at 50 characters and author lists to first 2 authors + "et al." if more than 2.

Print the save path:

> 💾 Metadata saved to: `PAPERS_DIR/`
