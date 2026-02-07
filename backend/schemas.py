from pydantic import BaseModel

# 👤 User Register
class RegisterRequest(BaseModel):
    username: str
    password: str


# 🔑 User Login
class LoginRequest(BaseModel):
    username: str
    password: str


# 🎵 Music Generation
class MusicRequest(BaseModel):
    prompt: str
    duration: int


# 📜 History Response
class HistoryItem(BaseModel):
    prompt: str
    duration: int
    time: str
