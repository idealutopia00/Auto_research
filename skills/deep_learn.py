"""
Skill: deep_learn
------------------
Advanced learning skill that operates on an existing domain workspace.

Behaviour:
1. Verifies the domain workspace exists.
2. Searches arXiv for *recent* and *advanced* papers on the topic.
3. Generates a structured deep-analysis Markdown note in notes/.
4. Registers the note in pipeline.json under the current (or latest) stage.
5. Optionally generates an AI-assisted analysis if OPENAI_API_KEY is set.
"""

from __future__ import annotations

import os
import textwrap
from datetime import datetime

import config
from pipelines.learning_pipeline import (
    add_note_to_stage,
    complete_activity,
    current_stage,
    load_pipeline,
    save_pipeline,
    stage_progress_summary,
)
from skills.search_papers import search_papers


def deep_learn(domain: str, subtopic: str | None = None) -> None:
    """Perform a deep-learning session for *domain*.

    This skill is intended for users who already have foundational knowledge
    and want to dive deeper into recent research.

    Args:
        domain:   Domain workspace name.
        subtopic: Optional sub-topic to narrow the search (e.g. "transformers").
    """
    domain_dir = os.path.join(config.BASE_WORKSPACE, domain)
    if not os.path.isdir(domain_dir):
        raise FileNotFoundError(
            f"Domain workspace not found: {domain_dir}\n"
            "Run 'python agent.py init <domain>' first."
        )

    pipeline = load_pipeline(domain_dir)
    stage = current_stage(pipeline)

    topic = f"{domain} {subtopic}" if subtopic else domain

    print(f"\n{'='*60}")
    print(f"🔬 深入学习 (Deep Learning Session) — {domain}")
    if subtopic:
        print(f"   子主题 (Subtopic): {subtopic}")
    print(f"{'='*60}")
    print(f"当前阶段 (Current Stage): {stage['id']}. {stage['name']}")
    print()

    # Search for recent & advanced papers
    print("🔍 搜索前沿论文 (Searching frontier papers)...")
    recent_papers = search_papers(
        domain,
        f"{topic} state of the art recent advances",
        max_results=config.MAX_PAPERS,
    )

    # Create deep-analysis note
    note_path = _create_deep_note(domain_dir, domain, subtopic, stage, recent_papers)
    add_note_to_stage(pipeline, note_path)
    complete_activity(pipeline, "deep_search")

    print(f"\n📝 深度笔记已保存 (Deep note saved): {note_path}")

    save_pipeline(domain_dir, pipeline)

    print(f"\n{'='*60}")
    print("📊 当前进度 (Progress):")
    print(stage_progress_summary(pipeline))
    print(f"{'='*60}\n")


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _create_deep_note(
    domain_dir: str,
    domain: str,
    subtopic: str | None,
    stage: dict,
    papers: list,
) -> str:
    notes_dir = os.path.join(domain_dir, config.NOTES_DIR)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_subtopic = subtopic.replace(" ", "_") if subtopic else "general"
    filename = f"deep_{safe_subtopic}_{timestamp}.md"
    note_path = os.path.join(notes_dir, filename)

    content = _render_deep_note(domain, subtopic, stage, papers)

    if config.OPENAI_API_KEY:
        try:
            analysis = _llm_deep_analysis(domain, subtopic, papers)
            content += "\n\n## AI 深度分析 (AI Deep Analysis)\n\n" + analysis
        except Exception as exc:  # noqa: BLE001
            print(f"[deep_learn] LLM analysis skipped: {exc}")

    with open(note_path, "w", encoding="utf-8") as fp:
        fp.write(content)

    return note_path


def _render_deep_note(
    domain: str,
    subtopic: str | None,
    stage: dict,
    papers: list,
) -> str:
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    full_topic = f"{domain} – {subtopic}" if subtopic else domain

    papers_lines = []
    for p in papers:
        authors = ", ".join(p.get("authors", [])[:3])
        if len(p.get("authors", [])) > 3:
            authors += " et al."
        papers_lines.append(f"### [{p['id']}] {p['title']}")
        papers_lines.append(f"**Authors:** {authors}  ")
        papers_lines.append(f"**Published:** {p.get('published', 'N/A')[:10]}  ")
        papers_lines.append(f"**PDF:** {p.get('pdf_url', 'N/A')}  ")
        papers_lines.append(f"**Categories:** {', '.join(p.get('categories', []))}  ")
        papers_lines.append("")
        papers_lines.append(f"> **Abstract:** {p.get('abstract', '')[:500]}...")
        papers_lines.append("")
        papers_lines.append("**个人分析 (Personal Analysis):**")
        papers_lines.append("")
        papers_lines.append("> ✏️  填写对本文的分析和思考")
        papers_lines.append("")
        papers_lines.append("---")
        papers_lines.append("")

    papers_section = "\n".join(papers_lines) if papers_lines else "> 未找到相关论文"

    return textwrap.dedent(f"""\
        # {full_topic} – 深度学习笔记

        - **学习类型 (Type):** 深入研究 (Deep Learning)
        - **阶段 (Stage):** {stage['id']}. {stage['name']}
        - **时间 (Date):** {created_at}

        ## 研究问题 (Research Questions)

        > ✏️  记录本次深入学习想要解答的核心问题

        - 

        ## 关键发现 (Key Findings)

        > ✏️  填写阅读论文后的主要发现

        -

        ## 前沿论文分析 (Frontier Paper Analysis)

        {papers_section}

        ## 综合讨论 (Synthesis & Discussion)

        > ✏️  对比各篇论文，归纳领域趋势

        ## 未解决问题 (Open Problems)

        -

        ## 参考文献 (References)

        > 由上方论文列表自动填充
    """)


def _llm_deep_analysis(domain: str, subtopic: str | None, papers: list) -> str:
    """Generate an AI deep-analysis summary using OpenAI."""
    try:
        from openai import OpenAI  # type: ignore
    except ImportError:
        return "(openai package not installed)"

    paper_titles = "\n".join(f"- {p['title']}" for p in papers[:5])
    topic = f"{domain} / {subtopic}" if subtopic else domain

    prompt = (
        f"You are a research mentor. A student is doing deep research on '{topic}'. "
        f"Based on the following recent papers:\n{paper_titles}\n\n"
        "Write a 200-word bilingual (Chinese and English) synthesis that:\n"
        "1. Identifies the main research trends\n"
        "2. Highlights key technical challenges\n"
        "3. Suggests promising future directions"
    )

    client = OpenAI(api_key=config.OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=config.OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
    )
    return response.choices[0].message.content.strip()
