def recommend(emotion, music_mood):
    if emotion == "sad":
        return "Try calm healing instrumental music."
    if emotion == "joy":
        return "Play energetic uplifting tracks!"
    return f"Recommended mood: {music_mood}"
