import torch
import soundfile as sf
import numpy as np
import librosa
import json
from datetime import datetime
import os

from transformers import MusicgenForConditionalGeneration, AutoProcessor

# Device setup
device = "cuda" if torch.cuda.is_available() else "cpu"

print("🎵 Loading MusicGen model...")
model = MusicgenForConditionalGeneration.from_pretrained(
    "facebook/musicgen-small",
    torch_dtype=torch.float16 if device == "cuda" else torch.float32
).to(device)

processor = AutoProcessor.from_pretrained("facebook/musicgen-small")
print("✅ MusicGen loaded!")


# 🎼 Melody / Beat Separation (heavy task)
def separate_audio(audio_np, sr):
    harmonic, percussive = librosa.effects.hpss(audio_np)

    melody_path = "melody.wav"
    beat_path = "beats.wav"

    sf.write(melody_path, harmonic, sr)
    sf.write(beat_path, percussive, sr)

    return melody_path, beat_path

HISTORY_FILE = "history.json"

def save_to_history(prompt, duration, file_path):
    entry = {
        "prompt": prompt,
        "duration": duration,
        "file": file_path,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # File exist nahi karti to create
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w") as f:
            json.dump([], f)

    with open(HISTORY_FILE, "r") as f:
        data = json.load(f)

    data.append(entry)

    with open(HISTORY_FILE, "w") as f:
        json.dump(data, f, indent=4)

# 🚀 MAIN MUSIC GENERATOR
def generate_music(prompt, duration=8, fast_mode=True):

    print(f"🎧 Generating: '{prompt}' | Duration: {duration}s | Fast: {fast_mode}")

    inputs = processor(text=[prompt], return_tensors="pt").to(device)

    # 🎯 CORRECT token mapping for MusicGen
    tokens_per_second = 50

    if fast_mode:
        max_tokens = int(duration * tokens_per_second * 0.8)
    else:
        max_tokens = int(duration * tokens_per_second)

    with torch.no_grad():
        model.generation_config.max_new_tokens = max_tokens

        audio_values = model.generate(
            **inputs,
            do_sample=True,
            guidance_scale=3.0
        )

    sampling_rate = model.config.audio_encoder.sampling_rate
    audio = audio_values[0].cpu().squeeze().numpy()

    # ✂ Force exact duration (important!)
    target_length = sampling_rate * duration
    if len(audio) > target_length:
        audio = audio[:target_length]

    full_path = "generated_music.wav"
    sf.write(full_path, audio, sampling_rate)
    save_to_history(prompt, duration, full_path)


    # ⚡ Fast mode skip heavy separation
    if fast_mode:
        return full_path, full_path, full_path

    melody_path, beat_path = separate_audio(audio, sampling_rate)
    return full_path, melody_path, beat_path
