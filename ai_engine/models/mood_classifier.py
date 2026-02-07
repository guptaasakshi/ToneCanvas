def classify_mood(tempo, energy):
    if tempo > 120 and energy > 0.05:
        return "Energetic"
    elif energy < 0.03:
        return "Calm"
    else:
        return "Emotional"
