from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .db import DatabaseUnavailableError, close_driver
from .routers import people, projects, skills, graph

app = FastAPI(title="TalentGraph API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(graph.router)
app.include_router(people.router)
app.include_router(projects.router)
app.include_router(skills.router)


@app.exception_handler(DatabaseUnavailableError)
async def db_unavailable_handler(request: Request, exc: DatabaseUnavailableError):
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.on_event("shutdown")
def shutdown_event():
    close_driver()


@app.get("/")
def root():
    return {"service": "TalentGraph API", "status": "running"}
