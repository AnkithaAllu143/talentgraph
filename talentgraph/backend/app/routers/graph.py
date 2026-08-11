from fastapi import APIRouter

from ..db import verify_connectivity

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health():
    ok = verify_connectivity()
    return {"database_connected": ok}
