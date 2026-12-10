from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.auth import service
from app.auth.schemas import Token, UserCreate, UserOut
from app.deps import get_current_user, get_db
from app.limiter import limiter
from app.security import create_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    if service.get_by_email(db, data.email):
        raise HTTPException(409, "Email already registered")
    return service.create_user(db, data.email, data.password)


@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
def login(request: Request, form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = service.authenticate(db, form.username, form.password)
    if not user:
        raise HTTPException(401, "Wrong email or password")
    return Token(access_token=create_token(user.id, user.role))


@router.get("/me", response_model=UserOut)
def me(user=Depends(get_current_user)):
    return user
