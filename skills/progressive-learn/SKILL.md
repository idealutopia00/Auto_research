---
name: progressive-learn
description: Run a guided, stage-by-stage learning session for a research domain. Progresses through five stages from "concept introduction" to "deep research". Use when the user says "learn", "study", "beginner learning", "渐进式学习", "入门学习", or wants a structured guided session for a domain.
argument-hint: <domain-name> [--advance]
allowed-tools: Bash(*), Read, Write
---

# Progressive Learn — Guided Stage-by-Stage Learning Session

Domain: **$ARGUMENTS**

## Constants

- **WORKSPACE** — Default: `workspace/`. Override with `AUTO_RESEARCH_WORKSPACE`.
- **MAX_PAPERS = 5** — Papers fetched per session.
- **ADVANCE = false** — Mark stage complete and move to next when `--advance` flag is present.

> Override examples:
> - `/progressive-learn machine_learning`          — run current stage session
> - `/progressive-learn machine_learning --advance` — run session, then advance stage

## Workflow

### Step 1: Parse Arguments

Parse `$ARGUMENTS`:

- **Domain**: first whitespace-delimited token
- **`--advance`**: set ADVANCE to true

Resolve workspace:

```bash
WORKSPACE="${AUTO_RESEARCH_WORKSPACE:-workspace}"
DOMAIN_DIR="$WORKSPACE/DOMAIN"
```

If `$DOMAIN_DIR` or `$DOMAIN_DIR/pipeline.json` does not exist, stop and print:

> ❌ Domain workspace not found: `DOMAIN_DIR`  
> Run `/init-domain DOMAIN` first.

### Step 2: Load Pipeline State

Read and parse `$DOMAIN_DIR/pipeline.json`.

Identify the current stage: the stage object whose `"status"` is `"in_progress"` (or the one whose `"id"` matches `"current_stage"`).

Print the stage header:

```
============================================================
📚 Progressive Learning — DOMAIN
============================================================
Current Stage : N. STAGE_NAME
Goal          : STAGE_DESCRIPTION
------------------------------------------------------------
```

### Step 3: Select Activity

Find the first activity in the stage's `"activities"` list that is NOT in `"completed_activities"`.

If all activities are already completed, use the first activity (repeat).

Print:

```
🎯 Activity: ACTIVITY_NAME
```

### Step 4: Search Papers (when activity involves reading/searching)

When the activity name contains `search`, `read`, `survey`, or `textbook`, search arXiv for relevant papers using an inline Python fetch (no external package needed). Choose the query based on stage ID:

| Stage | Query template |
|-------|---------------|
| 1     | `DOMAIN introduction overview` |
| 2     | `DOMAIN survey tutorial` |
| 3     | `DOMAIN seminal paper` |
| 4     | `DOMAIN recent advances state of the art` |
| 5     | `DOMAIN research` |

```bash
python3 - <<'PYEOF'
import json, urllib.parse, urllib.request, xml.etree.ElementTree as ET

QUERY = "STAGE_QUERY"
MAX   = 5
NS    = "http://www.w3.org/2005/Atom"
q     = urllib.parse.quote(QUERY)
url   = (f"https://export.arxiv.org/api/query"
         f"?search_query=all:{q}&start=0&max_results={MAX}"
         f"&sortBy=relevance&sortOrder=descending")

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
        papers.append({"id":aid,"title":title,"authors":auths,"abstract":abstr[:400],
                       "published":pub,"categories":cats,
                       "pdf_url":f"https://arxiv.org/pdf/{aid}.pdf"})
    print(json.dumps(papers, ensure_ascii=False))
except Exception as e:
    print(json.dumps([]))
PYEOF
```

Save each paper's metadata to `$DOMAIN_DIR/papers/<arxiv_id>.json` (skip if file already exists).

### Step 5: Create Session Note

Generate a structured Markdown note and write it to:

```
$DOMAIN_DIR/notes/stage{N}_{ACTIVITY}_{YYYYMMDD_HHMMSS}.md
```

Note template:

```markdown
# DOMAIN — 学习笔记 (Learning Note)

- **阶段 (Stage):** N. STAGE_NAME
- **活动 (Activity):** ACTIVITY_NAME
- **时间 (Date):** YYYY-MM-DD HH:MM

## 阶段目标 (Stage Goal)

STAGE_DESCRIPTION

## 学习内容 (Study Notes)

> ✏️ Write your key takeaways and insights here.

## 关键概念 (Key Concepts)

-

## 问题与困惑 (Questions)

-

## 下一步 (Next Steps)

- NEXT_STEP_HINT

## 相关文献 (Related Papers)

PAPERS_LIST
```

For `PAPERS_LIST`, render each found paper as:

```markdown
- **TITLE**
  Authors: AUTHOR1, AUTHOR2 et al.
  Published: DATE
  PDF: PDF_URL
  > ABSTRACT_FIRST_300_CHARS...
```

For `NEXT_STEP_HINT`: if there are pending activities, name the next one; otherwise write "完成本阶段，进入下一阶段 (Complete stage, advance to next)".

### Step 6: Update `pipeline.json`

Using Python, read `pipeline.json`, make the following changes, and write it back:

1. Add the note file path to `stage["notes"]` (if not already present).
2. If the activity was search/read-based, append it to `stage["completed_activities"]` (if not already present).
3. Update `"updated_at"` to the current ISO timestamp.

If `--advance` flag is set:
- Mark the current stage `"status"` as `"completed"`.
- If a next stage exists, mark its `"status"` as `"in_progress"` and update `"current_stage"` to its `"id"`.
- Print: `✅ Stage N complete! Moving to Stage N+1: NEXT_STAGE_NAME`
- If already on the last stage, print: `🎉 All learning stages completed!`

```bash
python3 - <<'PYEOF'
import json, os, datetime

domain_dir = "DOMAIN_DIR"
note_path  = "NOTE_PATH"
activity   = "ACTIVITY_NAME"
advance    = ADVANCE_BOOL

pipeline_path = os.path.join(domain_dir, "pipeline.json")
with open(pipeline_path, "r", encoding="utf-8") as f:
    p = json.load(f)

sid = p["current_stage"]
stage = next(s for s in p["stages"] if s["id"] == sid)

if note_path not in stage["notes"]:
    stage["notes"].append(note_path)

if activity in stage["activities"] and activity not in stage["completed_activities"]:
    stage["completed_activities"].append(activity)

if advance:
    stage["status"] = "completed"
    stages = p["stages"]
    idx = next(i for i, s in enumerate(stages) if s["id"] == sid)
    if idx + 1 < len(stages):
        stages[idx+1]["status"] = "in_progress"
        p["current_stage"] = stages[idx+1]["id"]
        print(f"✅ Stage {sid} complete! Moving to Stage {stages[idx+1]['id']}: {stages[idx+1]['name']}")
    else:
        print("🎉 All learning stages completed!")

p["updated_at"] = datetime.datetime.now().isoformat(timespec="seconds")
with open(pipeline_path, "w", encoding="utf-8") as f:
    json.dump(p, f, ensure_ascii=False, indent=2)
PYEOF
```

### Step 7: Print Progress Summary

```
============================================================
📝 Note saved: notes/stage{N}_{ACTIVITY}_{TIMESTAMP}.md
📊 Progress:

  ✅ Stage 1: 概念入门 [completed]   (3/3 activities)
  🔄 Stage 2: 基础知识 [in_progress] (1/3 activities)
  ⏳ Stage 3: 经典文献 [pending]
  ⏳ Stage 4: 前沿研究 [pending]
  ⏳ Stage 5: 深入研究 [pending]

Next → /progressive-learn DOMAIN  (continue)
       /progressive-learn DOMAIN --advance  (finish stage & advance)
============================================================
```
