---
name: deep-learn
description: Deep research session for a domain or subtopic. Searches for frontier papers, generates a structured deep-analysis note, and updates pipeline progress. Use when the user says "deep learn", "advanced research", "深入学习", "deep dive", or wants to explore cutting-edge papers and synthesize findings on a specific topic.
argument-hint: <domain-name> ["subtopic"] [--no-save]
allowed-tools: Bash(*), Read, Write
---

# Deep Learn — Advanced Research Session

Domain / Topic: **$ARGUMENTS**

## Constants

- **WORKSPACE** — Default: `workspace/`. Override with `AUTO_RESEARCH_WORKSPACE`.
- **MAX_PAPERS = 10** — Number of frontier papers to fetch.
- **SAVE = true** — Set to false with `--no-save` to skip writing files (dry-run mode).

> Override examples:
> - `/deep-learn machine_learning`                              — deep session on whole domain
> - `/deep-learn machine_learning "transformer architecture"`   — focused on a subtopic
> - `/deep-learn nlp "large language models" --no-save`        — preview without writing

## Workflow

### Step 1: Parse Arguments

Parse `$ARGUMENTS`:

- **Domain**: first whitespace-delimited token
- **Subtopic**: optional text inside double quotes (e.g. `"transformer architecture"`)
- **`--no-save`**: set SAVE to false

Resolve paths:

```bash
WORKSPACE="${AUTO_RESEARCH_WORKSPACE:-workspace}"
DOMAIN_DIR="$WORKSPACE/DOMAIN"
```

If `$DOMAIN_DIR` or `$DOMAIN_DIR/pipeline.json` does not exist, stop and print:

> ❌ Domain workspace not found: `DOMAIN_DIR`  
> Run `/init-domain DOMAIN` first.

### Step 2: Load Pipeline State

Read and parse `$DOMAIN_DIR/pipeline.json`. Identify the current stage.

Compose the research topic:
- If subtopic is given: `DOMAIN — SUBTOPIC`
- Otherwise: `DOMAIN`

Print the session header:

```
============================================================
🔬 Deep Learning Session — FULL_TOPIC
============================================================
Current Stage : N. STAGE_NAME
```

### Step 3: Search Frontier Papers

Build the arXiv query:
- With subtopic: `DOMAIN SUBTOPIC state of the art recent advances`
- Without subtopic: `DOMAIN state of the art recent advances`

Fetch papers inline (no extra packages needed):

```bash
python3 - <<'PYEOF'
import json, urllib.parse, urllib.request, xml.etree.ElementTree as ET

QUERY = "FULL_QUERY"
MAX   = 10
NS    = "http://www.w3.org/2005/Atom"
q     = urllib.parse.quote(QUERY)
url   = (f"https://export.arxiv.org/api/query"
         f"?search_query=all:{q}&start=0&max_results={MAX}"
         f"&sortBy=submittedDate&sortOrder=descending")

try:
    with urllib.request.urlopen(url, timeout=30) as r:
        root = ET.fromstring(r.read())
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
    print(json.dumps(papers, ensure_ascii=False))
except Exception as e:
    print(json.dumps([]))
PYEOF
```

Print: `🔍 Found N frontier papers for "FULL_QUERY"`.

If SAVE is true, write each paper's metadata to `$DOMAIN_DIR/papers/<arxiv_id>.json` (skip if already present).

### Step 4: Create Deep-Analysis Note

Generate a structured deep-analysis Markdown note and write it to:

```
$DOMAIN_DIR/notes/deep_{SAFE_SUBTOPIC}_{YYYYMMDD_HHMMSS}.md
```

Where `SAFE_SUBTOPIC` is the subtopic with spaces replaced by underscores, or `general` if no subtopic.

Note template:

```markdown
# FULL_TOPIC — 深度学习笔记 (Deep Research Note)

- **学习类型 (Type):** 深入研究 (Deep Research)
- **阶段 (Stage):** N. STAGE_NAME
- **时间 (Date):** YYYY-MM-DD HH:MM

## 研究问题 (Research Questions)

> ✏️ Write the core questions you want to answer in this session.

-

## 关键发现 (Key Findings)

> ✏️ Fill in the major findings after reading papers.

-

## 前沿论文分析 (Frontier Paper Analysis)

PAPER_SECTIONS

## 综合讨论 (Synthesis & Discussion)

> ✏️ Compare papers and summarize field trends.

## 未解决问题 (Open Problems)

-

## 参考文献 (References)

> Auto-populated from the paper list above.
```

For each paper in `PAPER_SECTIONS`, render:

```markdown
### [ARXIV_ID] TITLE

**Authors:** AUTHOR1, AUTHOR2 et al.
**Published:** DATE
**Categories:** CATEGORIES
**PDF:** PDF_URL
**Abstract URL:** ABS_URL

> **Abstract:** ABSTRACT_FIRST_500_CHARS...

**个人分析 (Personal Analysis):**

> ✏️ Write your analysis and thoughts on this paper.

---
```

If no papers were found, render `> 未找到相关论文 (No papers found)` in the analysis section.

### Step 5: Update `pipeline.json`

When SAVE is true:

```bash
python3 - <<'PYEOF'
import json, os, datetime

domain_dir = "DOMAIN_DIR"
note_path  = "NOTE_PATH"

pipeline_path = os.path.join(domain_dir, "pipeline.json")
with open(pipeline_path, "r", encoding="utf-8") as f:
    p = json.load(f)

sid   = p["current_stage"]
stage = next(s for s in p["stages"] if s["id"] == sid)

if note_path not in stage["notes"]:
    stage["notes"].append(note_path)

if "deep_search" in stage["activities"] and "deep_search" not in stage["completed_activities"]:
    stage["completed_activities"].append("deep_search")

p["updated_at"] = datetime.datetime.now().isoformat(timespec="seconds")

with open(pipeline_path, "w", encoding="utf-8") as f:
    json.dump(p, f, ensure_ascii=False, indent=2)

print("pipeline.json updated")
PYEOF
```

### Step 6: Print Summary

```
============================================================
📝 Deep note saved: notes/deep_{SAFE_SUBTOPIC}_{TIMESTAMP}.md

Papers retrieved    : N
Papers metadata saved to: papers/

📊 Stage N progress: X/Y activities complete

Next → /research-status DOMAIN        (view full progress)
       /deep-learn DOMAIN "new topic"  (dive into another subtopic)
============================================================
```
