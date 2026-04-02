# Auto_research — AI-Driven Domain Learning Skills

> 🌙 **Let Claude Code or Codex do your research.** Wake up to find papers collected, notes written, and learning stages advanced — autonomously.

> 🪶 **Zero dependencies, zero lock-in.** Every skill is a single `SKILL.md` file — plain Markdown readable by any LLM agent. No Python packages to install, no database, no framework. Copy a skill folder into `~/.claude/skills/` and start learning immediately.

[中文版 README](README_CN.md) | English

---

## Skills

| Skill | Invoke | Description |
|-------|--------|-------------|
| **init-domain** | `/init-domain <domain>` | Create a research workspace (notes/, papers/, pipeline.json) |
| **search-papers** | `/search-papers <domain> "<query>"` | Search arXiv and save paper metadata |
| **progressive-learn** | `/progressive-learn <domain>` | Stage-by-stage guided learning session |
| **deep-learn** | `/deep-learn <domain> ["subtopic"]` | Deep research session with frontier papers |
| **research-status** | `/research-status <domain>` | View learning progress across all stages |

---

## Quick Start

### 1. Install the skills

**Claude Code** — copy to your skills directory:

```bash
cp -r skills/init-domain       ~/.claude/skills/
cp -r skills/search-papers     ~/.claude/skills/
cp -r skills/progressive-learn ~/.claude/skills/
cp -r skills/deep-learn        ~/.claude/skills/
cp -r skills/research-status   ~/.claude/skills/
```

**Codex CLI** — point to the skills directory or copy similarly.

### 2. Initialize a domain

```
/init-domain machine_learning
```

Creates:

```
workspace/
└── machine_learning/
    ├── notes/           # Markdown notes generated each session
    ├── papers/          # JSON paper metadata (+ optional PDFs)
    ├── pipeline.json    # Learning stage tracker
    └── README.md
```

### 3. Start learning

```
/progressive-learn machine_learning
```

The agent will:
1. Read your current stage from `pipeline.json`
2. Search arXiv for relevant papers
3. Write a structured Markdown note to `notes/`
4. Update your progress

### 4. Advance when ready

```
/progressive-learn machine_learning --advance
```

### 5. Deep-dive on a subtopic

```
/deep-learn machine_learning "transformer architecture"
```

### 6. Check your progress

```
/research-status machine_learning
```

---

## Learning Stages

| # | Stage | Goal |
|---|-------|------|
| 1 | 概念入门 (Concept Introduction) | Learn basic concepts, terminology, and key problems |
| 2 | 基础知识 (Foundational Knowledge) | Study foundational theories and methods |
| 3 | 经典文献 (Classic Literature) | Read and analyze seminal papers |
| 4 | 前沿研究 (Frontier Research) | Track latest progress, identify open problems |
| 5 | 深入研究 (Deep Research) | Pick a sub-direction, do deep research and experiments |

---

## Project Structure

```
Auto_research/
├── README.md
├── README_CN.md
└── skills/
    ├── init-domain/
    │   └── SKILL.md        # Initialize domain workspace
    ├── search-papers/
    │   └── SKILL.md        # Search arXiv papers
    ├── progressive-learn/
    │   └── SKILL.md        # Stage-by-stage guided learning
    ├── deep-learn/
    │   └── SKILL.md        # Deep research session
    └── research-status/
        └── SKILL.md        # Learning progress report
```

---

## How It Works

Each skill is a plain Markdown file with a YAML frontmatter header. When you run `/skill-name arguments` in Claude Code or Codex, the agent reads the `SKILL.md` and follows the workflow instructions — searching arXiv, writing files, updating JSON state — using only Python's standard library (no `pip install` required).

```
┌──────────────────────────────┐
│  Claude Code / Codex CLI     │
│  reads SKILL.md              │
│  follows workflow steps      │
│  executes inline Python/bash │
└──────────────────────────────┘
         │
         ▼
  workspace/<domain>/
    notes/  papers/  pipeline.json
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `AUTO_RESEARCH_WORKSPACE` | `./workspace` | Root directory for all domain workspaces |

---

## License

MIT
