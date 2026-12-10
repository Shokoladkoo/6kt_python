from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Project


def create(db: Session, title: str, owner_id: int) -> Project:
    p = Project(title=title, owner_id=owner_id)
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


def list_for(db: Session, user) -> list[Project]:
    q = select(Project)
    if user.role != "admin":
        q = q.where(Project.owner_id == user.id)
    return list(db.scalars(q))


def delete(db: Session, project: Project) -> None:
    db.delete(project)
    db.commit()
