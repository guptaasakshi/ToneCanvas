from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models import User
from ..schemas import RegisterRequest, LoginRequest

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    user = User(username=req.username, password=req.password)
    db.add(user)
    db.commit()
    return {"message": "User registered"}

@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(username=req.username, password=req.password).first()
    if user:
        return {"message": "Login success"}
    return {"error": "Invalid credentials"}
