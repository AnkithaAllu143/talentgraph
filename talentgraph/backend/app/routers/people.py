from fastapi import APIRouter, HTTPException

from ..db import run_query, DatabaseUnavailableError
from ..queries import cypher

router = APIRouter(prefix="/api/people", tags=["people"])


@router.get("")
def list_people():
    try:
        return run_query(cypher.LIST_PEOPLE)
    except DatabaseUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.get("/{person_id}")
def get_person(person_id: str):
    try:
        rows = run_query(cypher.GET_PERSON, {"person_id": person_id})
    except DatabaseUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    if not rows or rows[0]["name"] is None:
        raise HTTPException(status_code=404, detail="Person not found")
    return rows[0]


@router.get("/{person_id}/neighborhood")
def get_neighborhood(person_id: str):
    try:
        rows = run_query(cypher.GET_PERSON_NEIGHBORHOOD, {"person_id": person_id})
    except DatabaseUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    if not rows or rows[0]["center_name"] is None:
        raise HTTPException(status_code=404, detail="Person not found")
    return rows[0]


@router.get("/connection/{person_a_id}/{person_b_id}")
def connection_path(person_a_id: str, person_b_id: str):
    try:
        rows = run_query(
            cypher.FIND_CONNECTION_PATH,
            {"person_a_id": person_a_id, "person_b_id": person_b_id},
        )
    except DatabaseUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    if not rows:
        return {"connected": False, "nodes": [], "hops": None}
    return {"connected": True, "nodes": rows[0]["nodes"], "hops": rows[0]["hops"]}
