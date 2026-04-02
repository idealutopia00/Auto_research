"""
Skill: progressive_learn
-------------------------
Guides the user through the current learning stage of their domain pipeline.

For each stage the skill:
1. Displays what the stage is about.
2. Searches arXiv for relevant introductory / survey papers (if arxiv is
   installed).
3. Creates a structured Markdown note in the domain's notes/ directory.
4. Marks the appropriate activity as completed in pipeline.json.

If an OpenAI key is configured the note content is enriched with an
LLM-generated overview; otherwise a template is used.
"""

from __future__ import annotations

import os
import textwrap
from datetime import datetime

import config
from pipelines.learning_pipeline import (
    add_note_to_stage,
    advance_stage,
    complete_activity,
    current_stage,
    load_pipeline,
    save_pipeline,
    stage_progress_summary,
)
from skills.search_papers import search_papers


def progressive_learn(domain: str, advance: bool = False) -> None:
    """Execute one learning session for *domain*.

    Args:
        domain:  Domain workspace name.
        advance: If *True*, mark the current stage as completed and move to
                 the next one after the session.
    """
    domain_dir = os.path.join(config.BASE_WORKSPACE, domain)
    if not os.path.isdir(domain_dir):
        raise FileNotFoundError(
            f"Domain workspace not found: {domain_dir}\n"
            "Run 'python agent.py init <domain>' first."
        )

    pipeline = load_pipeline(domain_dir)
    stage = current_stage(pipeline)

    print(f"\n{'='*60}")
    print(f"📚 渐进式学习 (Progressive Learning) — {domain}")
    print(f"{'='*60}")
    print(f"当前阶段 (Current Stage): {stage['id']}. {stage['name']}")
    print(f"目标 (Goal): {stage['description']}")
    print()

    # Determine the primary activity to work on
    pending = [a for a in stage["activities"] if a not in stage["completed_activities"]]
    activity = pending[0] if pending else stage["activities"][0]

    print(f"🎯 本次活动 (Activity): {activity}")
    print()

    # --- Search for papers when the activity calls for it ---
    papers: list = []
    if "search" in activity or "read" in activity:
        search_query = _build_search_query(domain, stage)
        papers = search_papers(domain, search_query, max_results=5)
        complete_activity(pipeline, activity)
    elif activity in ("note_taking", "paper_summary", "deep_note", "write_report"):
        complete_activity(pipeline, activity)

    # --- Create a Markdown note for this session ---
    note_path = _create_session_note(domain_dir, domain, stage, activity, papers)
    add_note_to_stage(pipeline, note_path)
    print(f"\n📝 笔记已保存 (Note saved): {note_path}")

    # --- Optionally advance the stage ---
    if advance:
        moved = advance_stage(pipeline)
        if moved:
            new_stage = current_stage(pipeline)
            print(f"\n✅ 阶段已完成！进入下一阶段: {new_stage['name']}")
        else:
            print("\n🎉 已完成所有学习阶段！")

    save_pipeline(domain_dir, pipeline)

    print(f"\n{'='*60}")
    print("📊 当前进度 (Progress):")
    print(stage_progress_summary(pipeline))
    print(f"{'='*60}\n")


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _build_search_query(domain: str, stage: dict) -> str:
    """Build an arXiv search query appropriate for the current learning stage."""
    stage_id = stage["id"]
    if stage_id == 1:
        return f"{domain} introduction overview"
    if stage_id == 2:
        return f"{domain} survey tutorial"
    if stage_id == 3:
        return f"{domain} seminal paper"
    if stage_id == 4:
        return f"{domain} recent advances state of the art"
    return f"{domain} research"


def _create_session_note(
    domain_dir: str,
    domain: str,
    stage: dict,
    activity: str,
    papers: list,
) -> str:
    """Write a Markdown note for this learning session and return its path."""
    notes_dir = os.path.join(domain_dir, config.NOTES_DIR)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"stage{stage['id']}_{activity}_{timestamp}.md"
    note_path = os.path.join(notes_dir, filename)

    content = _render_note(domain, stage, activity, papers)

    # Optionally enrich with LLM content
    if config.OPENAI_API_KEY:
        try:
            enriched = _llm_enrich(domain, stage, activity)
            content += "\n\n## AI 概述 (AI Overview)\n\n" + enriched
        except Exception as exc:  # noqa: BLE001
            print(f"[progressive_learn] LLM enrichment skipped: {exc}")

    with open(note_path, "w", encoding="utf-8") as fp:
        fp.write(content)

    return note_path


def _render_note(domain: str, stage: dict, activity: str, papers: list) -> str:
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    papers_section = ""
    if papers:
        lines = ["\n## 相关文献 (Related Papers)\n"]
        for p in papers:
            authors = ", ".join(p.get("authors", [])[:3])
            if len(p.get("authors", [])) > 3:
                authors += " et al."
            lines.append(f"- **{p['title']}**  ")
            lines.append(f"  Authors: {authors}  ")
            lines.append(f"  Published: {p.get('published', 'N/A')[:10]}  ")
            lines.append(f"  PDF: {p.get('pdf_url', 'N/A')}  ")
            lines.append(f"  > {p.get('abstract', '')[:300]}...")
            lines.append("")
        papers_section = "\n".join(lines)

    return textwrap.dedent(f"""\
        # {domain} – 学习笔记

        - **阶段 (Stage):** {stage['id']}. {stage['name']}
        - **活动 (Activity):** {activity}
        - **时间 (Date):** {created_at}

        ## 阶段目标 (Stage Goal)

        {stage['description']}

        ## 学习内容 (Study Notes)

        > ✏️  在此处填写本次学习的关键内容和收获。

        ## 关键概念 (Key Concepts)

        - 

        ## 问题与困惑 (Questions)

        - 

        ## 下一步 (Next Steps)

        - {_next_step_hint(stage, activity)}
        {papers_section}
    """)


def _next_step_hint(stage: dict, activity: str) -> str:
    pending = [a for a in stage["activities"] if a != activity]
    if pending:
        return f"完成活动: {pending[0]}"
    return "完成本阶段，进入下一阶段"


def _llm_enrich(domain: str, stage: dict, activity: str) -> str:
    """Call OpenAI to generate a brief overview for the current learning stage."""
    try:
        from openai import OpenAI  # type: ignore
    except ImportError:
        return "(openai package not installed)"

    client = OpenAI(api_key=config.OPENAI_API_KEY)
    prompt = (
        f"You are a research mentor. The student is learning about '{domain}' "
        f"and is currently at stage '{stage['name']}' (goal: {stage['description']}). "
        f"The current activity is '{activity}'. "
        "Please provide a concise 150-word Chinese + English bilingual overview of what "
        "the student should focus on at this stage, key concepts to understand, and "
        "recommended learning resources."
    )
    response = client.chat.completions.create(
        model=config.OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=400,
    )
    return response.choices[0].message.content.strip()
