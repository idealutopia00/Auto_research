"""
Global configuration for the Auto_research agent.
"""

import os

# Base directory where all domain workspaces are stored
BASE_WORKSPACE = os.environ.get("AUTO_RESEARCH_WORKSPACE", os.path.join(os.path.dirname(__file__), "workspace"))

# OpenAI API key (optional – enables LLM-powered summaries and suggestions)
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")

# Default OpenAI model to use when the key is present
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

# Maximum number of arXiv papers to fetch per search
MAX_PAPERS = int(os.environ.get("AUTO_RESEARCH_MAX_PAPERS", "10"))

# Beginner progressive-learning stage definitions
# Each stage has a name and a list of recommended activity types
LEARNING_STAGES = [
    {
        "id": 1,
        "name": "概念入门 (Concept Introduction)",
        "description": "了解领域基本概念、术语和主要问题",
        "activities": ["read_overview", "collect_resources", "note_taking"],
    },
    {
        "id": 2,
        "name": "基础知识 (Foundational Knowledge)",
        "description": "系统学习领域的基础理论与方法",
        "activities": ["read_textbook", "search_survey_papers", "note_taking"],
    },
    {
        "id": 3,
        "name": "经典文献 (Classic Literature)",
        "description": "阅读并分析领域内的经典论文",
        "activities": ["search_papers", "read_papers", "paper_summary"],
    },
    {
        "id": 4,
        "name": "前沿研究 (Frontier Research)",
        "description": "追踪最新研究进展，识别开放问题",
        "activities": ["search_recent_papers", "trend_analysis", "deep_note"],
    },
    {
        "id": 5,
        "name": "深入研究 (Deep Research)",
        "description": "选定细分方向，进行深入研究与实验",
        "activities": ["deep_search", "experiment", "write_report"],
    },
]

# Folder names inside each domain workspace
NOTES_DIR = "notes"
PAPERS_DIR = "papers"
PIPELINE_FILE = "pipeline.json"
DOMAIN_README = "README.md"
