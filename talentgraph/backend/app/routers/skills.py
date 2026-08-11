from fastapi import APIRouter, HTTPException

from ..db import run_query, DatabaseUnavailableError
from ..queries import cypher

router = APIRouter(prefix="/api/skills", tags=["skills"])


@router.get("")
def list_skills():
    try:
        return run_query(cypher.LIST_SKILLS)
    except DatabaseUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
