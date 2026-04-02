# Auto_research — AI 驱动的领域学习技能包

> 🌙 **让 Claude Code 或 Codex 帮你做研究。** 醒来时，论文已收集、笔记已生成、学习阶段已推进 —— 全程自动。

> 🪶 **零依赖，零锁定。** 每个技能只是一个 `SKILL.md` 文件 —— 纯 Markdown，任何 LLM 智能体都能读懂。无需安装 Python 包，没有数据库，没有框架。将技能文件夹复制到 `~/.claude/skills/`，即可开始学习。

[English README](README.md) | 中文版

---

## 技能一览

| 技能 | 调用方式 | 说明 |
|------|----------|------|
| **init-domain** | `/init-domain <领域>` | 创建研究工作区（notes/、papers/、pipeline.json） |
| **search-papers** | `/search-papers <领域> "<查询>"` | 搜索 arXiv 并保存论文元数据 |
| **progressive-learn** | `/progressive-learn <领域>` | 按阶段渐进式学习会话 |
| **deep-learn** | `/deep-learn <领域> ["子主题"]` | 深入研究会话，检索前沿论文 |
| **research-status** | `/research-status <领域>` | 查看所有阶段的学习进度 |

---

## 快速开始

### 1. 安装技能

**Claude Code** — 复制到技能目录：

```bash
cp -r skills/init-domain       ~/.claude/skills/
cp -r skills/search-papers     ~/.claude/skills/
cp -r skills/progressive-learn ~/.claude/skills/
cp -r skills/deep-learn        ~/.claude/skills/
cp -r skills/research-status   ~/.claude/skills/
```

**Codex CLI** — 同样复制到对应目录即可。

### 2. 初始化领域

```
/init-domain machine_learning
```

会创建如下结构：

```
workspace/
└── machine_learning/
    ├── notes/           # 每次会话生成的 Markdown 笔记
    ├── papers/          # JSON 论文元数据（可选 PDF）
    ├── pipeline.json    # 学习阶段追踪器
    └── README.md
```

### 3. 开始学习

```
/progressive-learn machine_learning
```

智能体将会：
1. 从 `pipeline.json` 读取当前阶段
2. 在 arXiv 搜索相关论文
3. 将结构化 Markdown 笔记写入 `notes/`
4. 更新学习进度

### 4. 推进阶段

```
/progressive-learn machine_learning --advance
```

### 5. 深入某个子主题

```
/deep-learn machine_learning "transformer architecture"
```

### 6. 查看学习进度

```
/research-status machine_learning
```

---

## 学习阶段

| # | 阶段 | 目标 |
|---|------|------|
| 1 | 概念入门 (Concept Introduction) | 了解基本概念、术语和主要问题 |
| 2 | 基础知识 (Foundational Knowledge) | 系统学习基础理论与方法 |
| 3 | 经典文献 (Classic Literature) | 阅读并分析经典论文 |
| 4 | 前沿研究 (Frontier Research) | 追踪最新进展，识别开放问题 |
| 5 | 深入研究 (Deep Research) | 选定细分方向，深入研究与实验 |

---

## 项目结构

```
Auto_research/
├── README.md
├── README_CN.md
└── skills/
    ├── init-domain/
    │   └── SKILL.md        # 初始化领域工作区
    ├── search-papers/
    │   └── SKILL.md        # 搜索 arXiv 论文
    ├── progressive-learn/
    │   └── SKILL.md        # 渐进式学习
    ├── deep-learn/
    │   └── SKILL.md        # 深入研究
    └── research-status/
        └── SKILL.md        # 学习进度报告
```

---

## 工作原理

每个技能都是一个带有 YAML 头部的纯 Markdown 文件。当你在 Claude Code 或 Codex 中运行 `/技能名 参数` 时，智能体会读取 `SKILL.md` 并按照工作流说明执行 —— 搜索 arXiv、写入文件、更新 JSON 状态 —— 仅使用 Python 标准库（无需 `pip install`）。

```
┌──────────────────────────────┐
│  Claude Code / Codex CLI     │
│  读取 SKILL.md               │
│  按工作流步骤执行             │
│  运行内联 Python / bash 代码  │
└──────────────────────────────┘
         │
         ▼
  workspace/<领域>/
    notes/  papers/  pipeline.json
```

---

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `AUTO_RESEARCH_WORKSPACE` | `./workspace` | 所有领域工作区的根目录 |

---

## 许可证

MIT
