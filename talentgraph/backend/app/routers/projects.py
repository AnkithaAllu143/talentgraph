from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..db import run_query, DatabaseUnavailableError
from ..queries import cypher

router = APIRouter(prefix="/api/projects", tags=["projects"])


class SkillGapRequest(BaseModel):
    selected_person_ids: list[str] = []


@router.get("")
def list_projects():
    try:
        return run_query(cypher.LIST_PROJECTS)
    except DatabaseUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.get("/{project_id}")
def get_project(project_id: str):
    try:
        rows = run_query(cypher.GET_PROJECT, {"project_id": project_id})
    except DatabaseUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    if not rows or rows[0]["name"] is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return rows[0]


@router.get("/{project_id}/candidates")
def match_candidates(project_id: str):
    """Flagship multi-hop query: skill match + client trust signal."""
    try:
        rows = run_query(cypher.MATCH_CANDIDATES_FOR_PROJECT, {"project_id": project_id})
    except DatabaseUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    return rows


@router.post("/{project_id}/skill-gaps")
def skill_gaps(project_id: str, body: SkillGapRequest):
    """Given a partially staffed project, find uncovered skills and ranked
    candidates for each, preferring people already connected to the team."""
    try:
        gaps = run_query(
            cypher.FIND_SKILL_GAPS,
            {"project_id": project_id, "selected_person_ids": body.selected_person_ids},
        )
        for gap in gaps:
            gap["candidates"] = run_query(
                cypher.FIND_CANDIDATES_FOR_SKILL_GAP,
                {
                    "skill_id": gap["skill_id"],
                    "min_level": gap["min_level"],
                    "selected_person_ids": body.selected_person_ids,
                },
            )
    except DatabaseUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    return gaps
