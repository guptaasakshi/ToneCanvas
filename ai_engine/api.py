import sys
import os

from numpy import record
from tomlkit import datetime
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi import FastAPI
from pydantic import BaseModel
from models.music_generator import generate_music
import json
import os




app = FastAPI()

import os
import json

HISTORY_PATH = "history.json"


@app.get("/history")
def get_history():
    if not os.path.exists(HISTORY_PATH):
        return []
    
    with open(HISTORY_PATH, "r") as f:
        return json.load(f)


class MusicRequest(BaseModel):
    prompt: str
    duration: int

@app.post("/generate")
def generate(req: MusicRequest):
    music_file, melody_file, beat_file = generate_music(
        req.prompt,
        duration=req.duration,
        fast_mode=True
    )

    from datetime import datetime

    record = {
    "prompt": req.prompt,
    "duration": req.duration,
    "time": str(datetime.now())
    }

    if os.path.exists(HISTORY_PATH):
        with open(HISTORY_PATH, "r") as f:
            data = json.load(f)
    else:
        data = []
    data.append(record)

    with open(HISTORY_PATH, "w") as f:
        json.dump(data, f, indent=2)



    return {
        "music": music_file,
        "melody": melody_file,
        "beat": beat_file
    }
