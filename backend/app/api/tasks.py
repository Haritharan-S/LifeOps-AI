from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.task import Task
from app.database.database import get_db
from app.database.models import ActionDB


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)


@router.post("/")
def create_task(
    task: Task,
    db: Session = Depends(get_db)
):
    new_task = ActionDB(
        title=task.title,
        description=task.description,
        action_type="task",
        deadline=task.deadline,
        priority=task.priority,
        status=task.status,
        user_id=1
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


@router.get("/")
def get_tasks(
    db: Session = Depends(get_db)
):
    tasks = db.query(ActionDB).filter(
        ActionDB.action_type == "task",
        ActionDB.user_id == 1
    ).all()

    return tasks


@router.get("/{task_id}")
def get_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    task = db.query(ActionDB).filter(
        ActionDB.id == task_id,
        ActionDB.action_type == "task",
        ActionDB.user_id == 1
    ).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task