from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True)
    password = Column(String)

class MusicHistory(Base):
    __tablename__ = "music_history"
    id = Column(Integer, primary_key=True)
    username = Column(String)
    prompt = Column(String)
    duration = Column(Integer)
    file_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
