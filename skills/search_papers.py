"""
Skill: search_papers
---------------------
Search arXiv for papers related to a domain/query and save metadata to the
domain's papers/ directory.

Dependencies:
    pip install arxiv          # arXiv API client
    pip install requests       # HTTP downloads (optional PDF fetch)
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from typing import Any

import config

try:
    import arxiv  # type: ignore
    ARXIV_AVAILABLE = True
except ImportError:
    ARXIV_AVAILABLE = False


def search_papers(
    domain: str,
    query: str,
    max_results: int | None = None,
    download_pdf: bool = False,
) -> list[dict[str, Any]]:
    """Search arXiv for *query* and save results to the domain papers directory.

    Args:
        domain:       Domain workspace name.
        query:        Search query string.
        max_results:  Maximum number of results. Defaults to config.MAX_PAPERS.
        download_pdf: If *True* attempt to download PDF files.

    Returns:
        List of paper metadata dicts.
    """
    if not ARXIV_AVAILABLE:
        print(
            "[search_papers] ⚠  'arxiv' package not installed.\n"
            "  Install it with: pip install arxiv"
        )
        return []

    max_results = max_results or config.MAX_PAPERS
    papers_dir = _get_papers_dir(domain)

    print(f"[search_papers] Searching arXiv for: '{query}' (max {max_results})")

    client = arxiv.Client()
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance,
    )

    results: list[dict[str, Any]] = []
    try:
        paper_iter = list(client.results(search))
    except Exception as exc:  # noqa: BLE001
        print(f"[search_papers] ⚠  Could not reach arXiv: {exc}")
        print("  Results will be empty. Check your network connection.")
        return []

    for paper in paper_iter:
        meta = _paper_to_dict(paper)
        results.append(meta)

        # Save individual JSON metadata file
        safe_id = _safe_filename(paper.get_short_id())
        meta_path = os.path.join(papers_dir, f"{safe_id}.json")
        with open(meta_path, "w", encoding="utf-8") as fp:
            json.dump(meta, fp, ensure_ascii=False, indent=2)

        if download_pdf:
            pdf_path = os.path.join(papers_dir, f"{safe_id}.pdf")
            if not os.path.isfile(pdf_path):
                try:
                    paper.download_pdf(dirpath=papers_dir, filename=f"{safe_id}.pdf")
                    print(f"  📄 Downloaded PDF: {safe_id}.pdf")
                except Exception as exc:  # noqa: BLE001
                    print(f"  ⚠  Could not download PDF for {safe_id}: {exc}")

    # Save a combined index for easy browsing
    _save_search_index(papers_dir, query, results)

    print(f"[search_papers] Found {len(results)} papers → {papers_dir}")
    for r in results:
        print(f"  • [{r['id']}] {r['title']}")

    return results


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _get_papers_dir(domain: str) -> str:
    papers_dir = os.path.join(config.BASE_WORKSPACE, domain, config.PAPERS_DIR)
    if not os.path.isdir(papers_dir):
        raise FileNotFoundError(
            f"Papers directory not found: {papers_dir}\n"
            "Run 'python agent.py init <domain>' first."
        )
    return papers_dir


def _paper_to_dict(paper: Any) -> dict[str, Any]:
    return {
        "id": paper.get_short_id(),
        "title": paper.title,
        "authors": [str(a) for a in paper.authors],
        "abstract": paper.summary,
        "published": paper.published.isoformat() if paper.published else None,
        "updated": paper.updated.isoformat() if paper.updated else None,
        "pdf_url": paper.pdf_url,
        "entry_id": paper.entry_id,
        "categories": paper.categories,
        "fetched_at": datetime.now().isoformat(timespec="seconds"),
    }


def _save_search_index(papers_dir: str, query: str, results: list[dict[str, Any]]) -> None:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_query = re.sub(r"[^a-zA-Z0-9_\-\u4e00-\u9fff]", "_", query)[:40]
    index_path = os.path.join(papers_dir, f"search_{safe_query}_{timestamp}.json")
    with open(index_path, "w", encoding="utf-8") as fp:
        json.dump(
            {"query": query, "timestamp": timestamp, "results": results},
            fp,
            ensure_ascii=False,
            indent=2,
        )


def _safe_filename(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_\-.]", "_", name)
