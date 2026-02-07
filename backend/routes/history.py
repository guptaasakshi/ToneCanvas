from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models import MusicHistory

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/history/{username}")
def get_history(username: str, db: Session = Depends(get_db)):
    records = db.query(MusicHistory).filter_by(username=username).all()
    return records
