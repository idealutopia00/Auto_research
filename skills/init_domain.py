"""
Skill: init_domain
------------------
Initialize the workspace for a new learning domain.

Created directory layout:
    workspace/<domain>/
        notes/          – Markdown note files
        papers/         – Downloaded papers / other resources
        pipeline.json   – Progressive-learning progress tracker
        README.md       – Domain overview and study plan
"""

from __future__ import annotations

import json
import os
import textwrap
from datetime import datetime

import config
from pipelines.learning_pipeline import build_initial_pipeline


def init_domain(domain: str) -> str:
    """Create the workspace folder structure for *domain* and return the path.

    If the domain workspace already exists the function is idempotent – it
    will only create missing sub-directories or files so that existing notes
    and papers are never overwritten.

    Args:
        domain: The name of the research/study domain (e.g. "machine_learning").

    Returns:
        The absolute path to the domain workspace directory.
    """
    domain_dir = os.path.join(config.BASE_WORKSPACE, domain)
    notes_dir = os.path.join(domain_dir, config.NOTES_DIR)
    papers_dir = os.path.join(domain_dir, config.PAPERS_DIR)
    pipeline_file = os.path.join(domain_dir, config.PIPELINE_FILE)
    readme_file = os.path.join(domain_dir, config.DOMAIN_README)

    already_exists = os.path.isdir(domain_dir)

    # Create directories
    os.makedirs(notes_dir, exist_ok=True)
    os.makedirs(papers_dir, exist_ok=True)

    # Create pipeline.json only if it does not yet exist
    if not os.path.isfile(pipeline_file):
        pipeline = build_initial_pipeline(domain)
        with open(pipeline_file, "w", encoding="utf-8") as fp:
            json.dump(pipeline, fp, ensure_ascii=False, indent=2)

    # Create README.md only if it does not yet exist
    if not os.path.isfile(readme_file):
        _write_domain_readme(readme_file, domain)

    if already_exists:
        print(f"[init_domain] Domain workspace already exists – refreshed missing files.")
    else:
        print(f"[init_domain] Domain workspace created at: {domain_dir}")

    print(f"  notes/   → {notes_dir}")
    print(f"  papers/  → {papers_dir}")
    print(f"  pipeline → {pipeline_file}")
    print(f"  README   → {readme_file}")

    return domain_dir


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _write_domain_readme(path: str, domain: str) -> None:
    """Write an initial README.md with a study roadmap for *domain*."""
    created_at = datetime.now().strftime("%Y-%m-%d")
    stages_list = "\n".join(
        f"  {s['id']}. **{s['name']}** – {s['description']}"
        for s in config.LEARNING_STAGES
    )
    content = textwrap.dedent(f"""\
        # {domain} – Learning Workspace

        > Created: {created_at}

        ## 目录结构 (Directory Layout)

        ```
        {domain}/
        ├── notes/       # Markdown 笔记
        ├── papers/      # 下载的论文 / 其他资源
        ├── pipeline.json
        └── README.md
        ```

        ## 学习路线 (Learning Roadmap)

        {stages_list}

        ## 使用说明 (Usage)

        ```bash
        # 渐进式入门学习
        python agent.py learn {domain}

        # 深入学习（适合已有基础）
        python agent.py deep {domain}

        # 搜索相关论文
        python agent.py search {domain} "<query>"

        # 查看当前进度
        python agent.py status {domain}
        ```
    """)
    with open(path, "w", encoding="utf-8") as fp:
        fp.write(content)
