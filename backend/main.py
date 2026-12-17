from fastapi import FastAPI

from app.api.tasks import router as task_router
from app.api.sources import router as source_router
from app.api.actions import router as action_router
from app.api.proposals import router as proposal_router
from app.api.today import router as today_router
from app.api.graph import router as graph_router


app = FastAPI(
    title="LifeOps AI",
    version="0.1.0",
)


app.include_router(task_router)
app.include_router(source_router)
app.include_router(action_router)
app.include_router(proposal_router)
app.include_router(today_router)
app.include_router(graph_router)


@app.get("/")
def root():
    return {
        "message": "LifeOps AI backend is running"
    }