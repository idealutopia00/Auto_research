"""
Pipeline: learning_pipeline
----------------------------
Manages the progressive-learning pipeline stored in *pipeline.json* inside
each domain workspace.

Schema of pipeline.json:
{
  "domain": "<name>",
  "created_at": "<ISO timestamp>",
  "updated_at": "<ISO timestamp>",
  "current_stage": 1,          # 1-indexed stage id
  "stages": [
    {
      "id": 1,
      "name": "...",
      "description": "...",
      "status": "in_progress",  # pending | in_progress | completed
      "activities": [...],
      "completed_activities": [],
      "notes": []               # list of note file paths created in this stage
    },
    ...
  ]
}
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any

import config


def build_initial_pipeline(domain: str) -> dict[str, Any]:
    """Return the initial pipeline dict for *domain*."""
    now = _now()
    stages = []
    for i, stage_cfg in enumerate(config.LEARNING_STAGES):
        stages.append(
            {
                "id": stage_cfg["id"],
                "name": stage_cfg["name"],
                "description": stage_cfg["description"],
                "status": "in_progress" if i == 0 else "pending",
                "activities": list(stage_cfg["activities"]),
                "completed_activities": [],
                "notes": [],
            }
        )
    return {
        "domain": domain,
        "created_at": now,
        "updated_at": now,
        "current_stage": 1,
        "stages": stages,
    }


def load_pipeline(domain_dir: str) -> dict[str, Any]:
    """Load and return the pipeline dict from *domain_dir*/pipeline.json."""
    path = os.path.join(domain_dir, config.PIPELINE_FILE)
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"pipeline.json not found at {path}. "
            "Run 'python agent.py init <domain>' first."
        )
    with open(path, "r", encoding="utf-8") as fp:
        return json.load(fp)


def save_pipeline(domain_dir: str, pipeline: dict[str, Any]) -> None:
    """Persist *pipeline* back to disk."""
    pipeline["updated_at"] = _now()
    path = os.path.join(domain_dir, config.PIPELINE_FILE)
    with open(path, "w", encoding="utf-8") as fp:
        json.dump(pipeline, fp, ensure_ascii=False, indent=2)


def current_stage(pipeline: dict[str, Any]) -> dict[str, Any]:
    """Return the stage dict for the current active stage."""
    sid = pipeline["current_stage"]
    for stage in pipeline["stages"]:
        if stage["id"] == sid:
            return stage
    raise ValueError(f"Stage id {sid} not found in pipeline.")


def advance_stage(pipeline: dict[str, Any]) -> bool:
    """Mark the current stage as completed and move to the next one.

    Returns *True* if advanced, *False* if already on the last stage.
    """
    sid = pipeline["current_stage"]
    stages = pipeline["stages"]

    for i, stage in enumerate(stages):
        if stage["id"] == sid:
            stage["status"] = "completed"
            if i + 1 < len(stages):
                stages[i + 1]["status"] = "in_progress"
                pipeline["current_stage"] = stages[i + 1]["id"]
                return True
            return False  # already on last stage
    return False


def add_note_to_stage(pipeline: dict[str, Any], note_path: str) -> None:
    """Register *note_path* as a note created during the current stage."""
    stage = current_stage(pipeline)
    if note_path not in stage["notes"]:
        stage["notes"].append(note_path)


def complete_activity(pipeline: dict[str, Any], activity: str) -> None:
    """Mark *activity* as completed in the current stage."""
    stage = current_stage(pipeline)
    if activity in stage["activities"] and activity not in stage["completed_activities"]:
        stage["completed_activities"].append(activity)


def stage_progress_summary(pipeline: dict[str, Any]) -> str:
    """Return a human-readable progress summary."""
    lines = [f"域名 (Domain): {pipeline['domain']}", ""]
    for stage in pipeline["stages"]:
        icon = {"completed": "✅", "in_progress": "🔄", "pending": "⏳"}.get(
            stage["status"], "❓"
        )
        lines.append(f"{icon} Stage {stage['id']}: {stage['name']} [{stage['status']}]")
        if stage["status"] != "pending":
            done = len(stage["completed_activities"])
            total = len(stage["activities"])
            lines.append(f"     活动进度: {done}/{total}")
            if stage["notes"]:
                lines.append(f"     笔记: {len(stage['notes'])} 篇")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")
