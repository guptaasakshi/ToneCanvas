from fastapi import FastAPI
from .database import engine, Base
from .routes import auth, music, history

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(auth.router)
app.include_router(music.router)
app.include_router(history.router)
