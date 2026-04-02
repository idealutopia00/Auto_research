---
name: init-domain
description: Initialize a research domain workspace. Creates the directory layout (notes/, papers/, pipeline.json, README.md) needed by the other Auto_research skills. Use when the user says "init domain", "create workspace", "initialize research area", "新建领域", "初始化", or wants to start researching a new topic from scratch.
argument-hint: <domain-name>
allowed-tools: Bash(*), Read, Write
---

# Init Domain — Initialize a Research Workspace

Domain to initialize: **$ARGUMENTS**

## Constants

- **WORKSPACE** — Root directory for all domain workspaces. Default: `workspace/` relative to the project root. Override with env var `AUTO_RESEARCH_WORKSPACE`.
- **LEARNING_STAGES** — The five canonical learning stages used by `progressive-learn`.

## Workflow

### Step 1: Parse Arguments

Extract the domain name from `$ARGUMENTS`.

- If no argument is given, ask the user: "Please provide a domain name (e.g. `machine_learning`, `quantum_computing`)."
- Sanitize: replace spaces and special characters with underscores.
- Example: `"machine learning"` → `machine_learning`.

### Step 2: Resolve Workspace Path

```bash
WORKSPACE="${AUTO_RESEARCH_WORKSPACE:-workspace}"
DOMAIN_DIR="$WORKSPACE/DOMAIN_NAME"
echo "Domain directory: $DOMAIN_DIR"
```

If `$DOMAIN_DIR` already exists, check whether `pipeline.json` is present. If yes, print:

> ✅ Domain workspace **DOMAIN_NAME** already exists. Missing files will be created; existing notes and papers will NOT be overwritten.

Otherwise proceed to Step 3 normally.

### Step 3: Create Directory Structure

```bash
mkdir -p "$DOMAIN_DIR/notes"
mkdir -p "$DOMAIN_DIR/papers"
echo "✅ Created directories: notes/ and papers/"
```

### Step 4: Create `pipeline.json`

Write `$DOMAIN_DIR/pipeline.json` only if it does not yet exist:

```json
{
  "domain": "DOMAIN_NAME",
  "created_at": "CURRENT_ISO_TIMESTAMP",
  "updated_at": "CURRENT_ISO_TIMESTAMP",
  "current_stage": 1,
  "stages": [
    {
      "id": 1,
      "name": "概念入门 (Concept Introduction)",
      "description": "了解领域基本概念、术语和主要问题 — Learn the basic concepts, terminology, and key problems of the domain.",
      "status": "in_progress",
      "activities": ["read_overview", "collect_resources", "note_taking"],
      "completed_activities": [],
      "notes": []
    },
    {
      "id": 2,
      "name": "基础知识 (Foundational Knowledge)",
      "description": "系统学习领域的基础理论与方法 — Systematically study the foundational theories and methods.",
      "status": "pending",
      "activities": ["read_textbook", "search_survey_papers", "note_taking"],
      "completed_activities": [],
      "notes": []
    },
    {
      "id": 3,
      "name": "经典文献 (Classic Literature)",
      "description": "阅读并分析领域内的经典论文 — Read and analyze the seminal papers of the field.",
      "status": "pending",
      "activities": ["search_papers", "read_papers", "paper_summary"],
      "completed_activities": [],
      "notes": []
    },
    {
      "id": 4,
      "name": "前沿研究 (Frontier Research)",
      "description": "追踪最新研究进展，识别开放问题 — Track the latest research progress and identify open problems.",
      "status": "pending",
      "activities": ["search_recent_papers", "trend_analysis", "deep_note"],
      "completed_activities": [],
      "notes": []
    },
    {
      "id": 5,
      "name": "深入研究 (Deep Research)",
      "description": "选定细分方向，进行深入研究与实验 — Pick a sub-direction and conduct deep research and experiments.",
      "status": "pending",
      "activities": ["deep_search", "experiment", "write_report"],
      "completed_activities": [],
      "notes": []
    }
  ]
}
```

Replace `DOMAIN_NAME` and `CURRENT_ISO_TIMESTAMP` with the actual values.

### Step 5: Create `README.md`

Write `$DOMAIN_DIR/README.md` only if it does not yet exist:

```markdown
# DOMAIN_NAME — Learning Workspace

> Created: CURRENT_DATE

## Directory Layout

```
DOMAIN_NAME/
├── notes/          # Markdown learning notes
├── papers/         # Downloaded papers / JSON metadata
├── pipeline.json   # Learning progress tracker
└── README.md       # This file
```

## Learning Roadmap

| Stage | Name | Goal |
|-------|------|------|
| 1 | 概念入门 (Concept Introduction) | Learn basic concepts, terminology, and key problems |
| 2 | 基础知识 (Foundational Knowledge) | Study foundational theories and methods |
| 3 | 经典文献 (Classic Literature) | Read and analyze seminal papers |
| 4 | 前沿研究 (Frontier Research) | Track latest research, identify open problems |
| 5 | 深入研究 (Deep Research) | Deep research on a chosen sub-direction |

## How to Use These Skills

```
/search-papers DOMAIN_NAME "query"        # Search arXiv papers
/progressive-learn DOMAIN_NAME            # Guided stage-by-stage learning session
/progressive-learn DOMAIN_NAME --advance  # Complete current stage, advance to next
/deep-learn DOMAIN_NAME                   # Deep research session
/deep-learn DOMAIN_NAME "subtopic"        # Deep research on a specific subtopic
/research-status DOMAIN_NAME              # View current progress
```
```

### Step 6: Print Summary

Print a confirmation table:

```
✅ Domain workspace initialized!

  Domain      : DOMAIN_NAME
  Location    : DOMAIN_DIR
  notes/      : DOMAIN_DIR/notes/
  papers/     : DOMAIN_DIR/papers/
  pipeline    : DOMAIN_DIR/pipeline.json
  README      : DOMAIN_DIR/README.md

Next step → run: /progressive-learn DOMAIN_NAME
```
