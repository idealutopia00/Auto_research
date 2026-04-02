# Auto_research — 领域快速入门 Agent

A multi-skill CLI agent for rapidly bootstrapping learning in any research domain.
每个技能（Skill）独立成 Python 模块，通过统一入口 `agent.py` 调度。

---

## 功能 (Features)

| Skill | 命令 | 说明 |
|-------|------|------|
| **init_domain** | `python agent.py init <domain>` | 创建领域工作区（notes/、papers/、pipeline.json、README） |
| **progressive_learn** | `python agent.py learn <domain>` | 渐进式入门学习（逐阶段推进，搜索入门论文，生成笔记） |
| **deep_learn** | `python agent.py deep <domain>` | 深入学习（搜索前沿论文，生成深度分析笔记） |
| **search_papers** | `python agent.py search <domain> <query>` | 搜索 arXiv 论文并保存到 papers/ 目录 |
| **status** | `python agent.py status <domain>` | 查看当前学习进度 |

---

## 安装 (Installation)

```bash
pip install -r requirements.txt
```

如需 LLM 增强笔记，配置 OpenAI API Key：

```bash
export OPENAI_API_KEY="sk-..."
```

---

## 快速上手 (Quick Start)

```bash
# 1. 初始化领域工作区
python agent.py init machine_learning

# 2. 开始渐进式入门学习（会搜索入门论文并生成 Markdown 笔记）
python agent.py learn machine_learning

# 3. 完成当前阶段，进入下一阶段
python agent.py learn machine_learning --advance

# 4. 深入学习某个子主题
python agent.py deep machine_learning --subtopic "transformer architecture"

# 5. 单独搜索论文
python agent.py search machine_learning "attention mechanism" --max 5

# 6. 查看学习进度
python agent.py status machine_learning
```

---

## 工作区结构 (Workspace Layout)

```
workspace/
└── machine_learning/
    ├── notes/                  # Markdown 笔记
    │   ├── stage1_read_overview_20240101_120000.md
    │   └── deep_transformer_20240102_090000.md
    ├── papers/                 # 下载的论文 / JSON 元数据
    │   ├── 2301.12345.json
    │   └── search_attention_20240101_120000.json
    ├── pipeline.json           # 学习进度追踪
    └── README.md               # 领域概览与学习路线
```

---

## 学习阶段 (Learning Stages)

| Stage | 名称 | 目标 |
|-------|------|------|
| 1 | 概念入门 | 了解基本概念、术语和主要问题 |
| 2 | 基础知识 | 系统学习基础理论与方法 |
| 3 | 经典文献 | 阅读并分析经典论文 |
| 4 | 前沿研究 | 追踪最新研究进展 |
| 5 | 深入研究 | 选定细分方向，深入研究与实验 |

---

## 项目结构 (Project Structure)

```
Auto_research/
├── agent.py                    # 统一入口 (CLI)
├── config.py                   # 全局配置
├── requirements.txt
├── skills/
│   ├── init_domain.py          # 初始化领域工作区
│   ├── progressive_learn.py    # 渐进式入门学习
│   ├── deep_learn.py           # 深入学习
│   └── search_papers.py        # 搜索 arXiv 论文
├── pipelines/
│   └── learning_pipeline.py    # 学习流水线逻辑
└── workspace/                  # 运行时生成
    └── <domain>/
```

---

## 环境变量 (Environment Variables)

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `AUTO_RESEARCH_WORKSPACE` | `./workspace` | 工作区根目录 |
| `OPENAI_API_KEY` | _(空)_ | OpenAI Key（可选，启用 AI 增强笔记） |
| `OPENAI_MODEL` | `gpt-4o-mini` | 使用的 OpenAI 模型 |
| `AUTO_RESEARCH_MAX_PAPERS` | `10` | 每次搜索最大论文数 |
