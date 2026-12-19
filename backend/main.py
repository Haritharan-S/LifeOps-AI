from fastapi import Depends, FastAPI

from app.api.tasks import router as task_router
from app.api.sources import router as source_router
from app.api.actions import router as action_router
from app.api.proposals import router as proposal_router
from app.api.today import router as today_router
from app.api.graph import router as graph_router
from app.security import is_production, validate_security_config, verify_api_key


validate_security_config()
_is_prod = is_production()

app = FastAPI(
    title="LifeOps AI",
    version="0.1.0",
    docs_url=None if _is_prod else "/docs",
    redoc_url=None if _is_prod else "/redoc",
    openapi_url=None if _is_prod else "/openapi.json",
)

auth_dependencies = [Depends(verify_api_key)]

app.include_router(task_router, dependencies=auth_dependencies)
app.include_router(source_router, dependencies=auth_dependencies)
app.include_router(action_router, dependencies=auth_dependencies)
app.include_router(proposal_router, dependencies=auth_dependencies)
app.include_router(today_router, dependencies=auth_dependencies)
app.include_router(graph_router, dependencies=auth_dependencies)


@app.get("/")
def root():
    return {
        "message": "LifeOps AI backend is running"
    }