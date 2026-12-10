import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Project, Todo
from app.tasks import notify_todo_created


def create(db: Session, title: str, project: Project) -> Todo:
    t = Todo(title=title, project_id=project.id)
    db.add(t)
    db.commit()
    db.refresh(t)
    try:
        notify_todo_created.delay(t.id, t.title)  # Celery background task
    except Exception:  # брокер недоступен: задача уже сохранена, уведомление пропускаем
        logging.getLogger(__name__).exception("Celery broker unavailable")
    return t


def list_for_project(db: Session, project_id: int) -> list[Todo]:
    return list(db.scalars(select(Todo).where(Todo.project_id == project_id)))


def toggle(db: Session, todo: Todo) -> Todo:
    todo.done = not todo.done
    db.commit()
    db.refresh(todo)
    return todo
