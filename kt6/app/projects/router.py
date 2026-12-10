from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db, require_admin
from app.models import Project
from app.projects import service
from app.projects.schemas import ProjectCreate, ProjectOut

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectOut, status_code=201)
def create(data: ProjectCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.create(db, data.title, user.id)


@router.get("", response_model=list[ProjectOut])
def list_projects(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.list_for(db, user)


@router.delete("/{project_id}", status_code=204, dependencies=[Depends(require_admin)])  # RBAC
def delete(project_id: int, db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(404, "Project not found")
    service.delete(db, p)
