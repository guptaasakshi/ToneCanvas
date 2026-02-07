from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models import MusicHistory
from ..schemas import MusicRequest
from ai_engine.models.music_generator import generate_music


router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/generate")
def generate(req: MusicRequest, db: Session = Depends(get_db)):
    music_file, _, _ = generate_music(req.prompt, duration=req.duration, fast_mode=True)

    history = MusicHistory(
        username=req.username,
        prompt=req.prompt,
        duration=req.duration,
        file_path=music_file
    )
    db.add(history)
    db.commit()

    return {"music": music_file}
