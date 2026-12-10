from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db
from app.models import Project, Todo
from app.todos import service
from app.todos.schemas import TodoCreate, TodoOut

router = APIRouter(prefix="/todos", tags=["todos"])


def _own_project(db, project_id, user) -> Project:
    p = db.get(Project, project_id)
    if not p or (p.owner_id != user.id and user.role != "admin"):
        raise HTTPException(404, "Project not found")
    return p


@router.post("", response_model=TodoOut, status_code=201)
def create(data: TodoCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.create(db, data.title, _own_project(db, data.project_id, user))


@router.get("", response_model=list[TodoOut])
def list_todos(project_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _own_project(db, project_id, user)
    return service.list_for_project(db, project_id)


@router.patch("/{todo_id}/toggle", response_model=TodoOut)
def toggle(todo_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    t = db.get(Todo, todo_id)
    if not t:
        raise HTTPException(404, "Todo not found")
    _own_project(db, t.project_id, user)
    return service.toggle(db, t)
