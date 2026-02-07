import gradio as gr
import pandas as pd
from datetime import datetime
import os
import librosa
import librosa.display
import matplotlib.pyplot as plt
import json
import requests

from models.emotion_model import detect_emotion
from models.audio_analyzer import analyze_audio
# from models.music_generator import generate_music
from models.mood_classifier import classify_mood
from utils.recommender import recommend

current_user = {"username": None}
def login_user(username, password):
    res = requests.post(
        "http://127.0.0.1:8000/login",
        json={"username": username, "password": password}
    )

    if res.status_code == 200:
        current_user["username"] = username
        return "✅ Login Successful", gr.update(visible=False), gr.update(visible=True)
    return "❌ Wrong Username/Password", gr.update(), gr.update()

def register_user(username, password):
    res = requests.post(
        "http://127.0.0.1:8000/register",
        json={"username": username, "password": password}
    )
    if res.status_code == 200:
        return "✅ Account Created. Please login."
    return "❌ Username already exists"


HISTORY_FILE = "data/history.csv"
os.makedirs("data", exist_ok=True)


def generate_waveform(audio_path):
    y, sr = librosa.load(audio_path, sr=22050)
    
    plt.clf()
    plt.figure(figsize=(12, 4), facecolor='none')
    librosa.display.waveshow(y, sr=sr, color='#8b5cf6', linewidth=1.5)
    plt.title("AI Music Waveform Analysis", fontsize=14, color='#6366f1', pad=15)
    plt.xlabel("Time", color='#a78bfa')
    plt.ylabel("Amplitude", color='#a78bfa')
    plt.grid(True, alpha=0.1, color='#a78bfa')
    plt.tight_layout()
    
    img_path = "waveform.png"
    plt.savefig(img_path, dpi=100, facecolor='none', bbox_inches='tight', transparent=True)
    plt.close()
    
    return img_path


# ⚡ Main Processing Function
def process(prompt, mood_choice, genre_choice, duration):
    if not prompt.strip():
        return None, None, None, None, "❌ Please enter some text to describe your feelings."
    
    # 🎭 Emotion Detection
    emotion, score = detect_emotion(prompt)
    
    # 🧠 Smart Prompt Engineering
    final_prompt = (
        f"{genre_choice} {mood_choice} music expressing {emotion} emotion. "
        f"Feeling description: {prompt}"
    )
    
    # 🔥 CALL FASTAPI BACKEND INSTEAD OF LOCAL MODEL
    try:
        response = requests.post(
            "http://127.0.0.1:8000/generate",
            json={
                "prompt": final_prompt,
                "duration": int(duration)
            },
            timeout=300
        )
    except Exception as e:
        return None, None, None, None, f"❌ Backend not running: {e}"

    if response.status_code != 200:
        return None, None, None, None, "❌ Backend error while generating music."

    data = response.json()
    music_file = data["music"]
    melody_file = data["melody"]
    beat_file = data["beat"]

    waveform_img = generate_waveform(music_file)
    
    # 🎼 Audio Analysis
    tempo, energy = analyze_audio(music_file)
    music_mood = classify_mood(tempo, energy)
    
    # 💡 Recommendation
    suggestion = recommend(emotion, music_mood)
    
    # 📁 Save history
    row = {
        "time": datetime.now(),
        "text": prompt,
        "emotion": emotion,
        "genre": genre_choice,
        "style": mood_choice,
        "tempo": tempo,
        "energy": energy,
        "music_mood": music_mood
    }
    
    df = pd.DataFrame([row])
    if not os.path.exists(HISTORY_FILE):
        df.to_csv(HISTORY_FILE, index=False)
    else:
        df.to_csv(HISTORY_FILE, mode='a', header=False, index=False)
    
    info = f"""
🎭 Emotion: {emotion} ({score:.2f})
🎼 Genre: {genre_choice}
🎧 Style: {mood_choice}

🎼 Tempo: {tempo} BPM
⚡ Energy: {energy}

🎵 Music Mood: {music_mood}

💡 Suggestion:
{suggestion}
"""
    
    return music_file, melody_file, beat_file, waveform_img, info



# Get last 5 history entries
def get_history():
    try:
        if os.path.exists(HISTORY_FILE):
            df = pd.read_csv(HISTORY_FILE).tail(5)
            history_text = "📊 Recent Emotions:\n\n"
            for idx, row in df.iterrows():
                history_text += f"• {row['emotion']} - {row['genre']} ({row['style']})\n"
            return history_text
        else:
            return "📊 No history yet. Start creating!"
    except:
        return "📊 No history yet. Start creating!"

def load_history():
    import requests
    res = requests.get("http://127.0.0.1:8000/history")
    data = res.json()

    text = ""
    for item in reversed(data[-5:]):  # last 5
        text += f"🎵 {item['prompt']} | {item['duration']}s | {item['time']}\n"
    return text

# 🎨 Modern UI with Glassmorphism
custom_css = """
:root {
    --primary: #8b5cf6;
    --primary-light: #a78bfa;
    --secondary: #ec4899;
    --accent: #06b6d4;
    --bg-dark: #0f172a;
    --bg-light: #f8fafc;
    --glass: rgba(248, 250, 252, 0.1);
    --glass-border: rgba(165, 139, 250, 0.2);
}

* {
    margin: 0;
    padding: 0;
}

body {
    background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
    background-size: 400% 400%;
    animation: gradient-shift 15s ease infinite;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    position: relative;
    overflow-x: hidden;
}

@keyframes gradient-shift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* Animated Particles Background */
body::before {
    content: '';
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800"><defs><filter id="noise"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="4" result="noise"/></filter></defs><rect width="1200" height="800" fill="rgba(248,250,252,0.03)" filter="url(%23noise)"/></svg>');
    animation: particle-float 20s infinite ease-in-out;
    pointer-events: none;
    z-index: 0;
}

@keyframes particle-float {
    0%, 100% { transform: translateY(0px) translateX(0px); }
    50% { transform: translateY(-20px) translateX(10px); }
}

#component-0 {
    position: relative;
    z-index: 1;
    backdrop-filter: blur(10px);
}

.gradio-container {
    max-width: 1400px;
    margin: 0 auto;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.08) 0%, rgba(255, 255, 255, 0.02) 100%);
    backdrop-filter: blur(20px);
    border-radius: 30px;
    border: 1px solid rgba(255, 255, 255, 0.15);
    padding: 40px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
    animation: fade-in 0.8s ease-out;
}

@keyframes fade-in {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Glass Cards */
.glass-card {
    background: rgba(255, 255, 255, 0.08) !important;
    backdrop-filter: blur(15px) !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    border-radius: 20px !important;
    padding: 25px !important;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1) !important;
    transition: all 0.3s ease !important;
}

.glass-card:hover {
    background: rgba(255, 255, 255, 0.12) !important;
    border: 1px solid rgba(165, 139, 250, 0.3) !important;
    transform: translateY(-5px) !important;
    box-shadow: 0 12px 40px rgba(139, 92, 246, 0.2) !important;
}

/* Title Animation */
.title-animated {
    background: linear-gradient(135deg, #8b5cf6, #ec4899, #06b6d4, #8b5cf6);
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 2.5em;
    font-weight: 900;
    text-align: center;
    animation: gradient-animate 8s ease infinite, title-float 3s ease-in-out infinite;
    margin-bottom: 10px;
    letter-spacing: 2px;
}

@keyframes gradient-animate {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes title-float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-5px); }
}

/* Markdown Styling */
.prose {
    color: rgba(255, 255, 255, 0.9) !important;
}

.prose h1, .prose h2, .prose h3 {
    color: rgba(255, 255, 255, 0.95) !important;
}

/* Input Fields */
.gradio-textbox input,
.gradio-textbox textarea {
    background: rgba(255, 255, 255, 0.1) !important;
    border: 1px solid rgba(165, 139, 250, 0.3) !important;
    color: rgba(255, 255, 255, 0.9) !important;
    border-radius: 12px !important;
    padding: 12px 16px !important;
    backdrop-filter: blur(10px) !important;
    font-size: 14px !important;
    transition: all 0.3s ease !important;
}

.gradio-textbox input::placeholder,
.gradio-textbox textarea::placeholder {
    color: rgba(255, 255, 255, 0.5) !important;
}

.gradio-textbox input:focus,
.gradio-textbox textarea:focus {
    background: rgba(255, 255, 255, 0.15) !important;
    border: 1px solid rgba(139, 92, 246, 0.6) !important;
    box-shadow: 0 0 20px rgba(139, 92, 246, 0.3) !important;
    outline: none !important;
}

/* Dropdown Styling */
.gradio-dropdown select {
    background: rgba(255, 255, 255, 0.1) !important;
    border: 1px solid rgba(165, 139, 250, 0.3) !important;
    color: rgba(255, 255, 255, 0.9) !important;
    border-radius: 12px !important;
    padding: 12px 16px !important;
    backdrop-filter: blur(10px) !important;
    transition: all 0.3s ease !important;
}

.gradio-dropdown select:hover {
    background: rgba(255, 255, 255, 0.15) !important;
    border: 1px solid rgba(139, 92, 246, 0.5) !important;
}

.gradio-dropdown select:focus {
    border: 1px solid rgba(139, 92, 246, 0.8) !important;
    box-shadow: 0 0 20px rgba(139, 92, 246, 0.3) !important;
    outline: none !important;
}

/* Slider Styling */
.gradio-slider input[type="range"] {
    accent-color: #8b5cf6 !important;
}

.gradio-slider input[type="range"]::-webkit-slider-thumb {
    background: linear-gradient(135deg, #8b5cf6, #ec4899) !important;
    border-radius: 50% !important;
    box-shadow: 0 0 15px rgba(139, 92, 246, 0.5) !important;
    cursor: pointer !important;
}

/* Button Styling */
.gradio-button {
    background: linear-gradient(135deg, #8b5cf6 0%, #ec4899 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 15px !important;
    padding: 15px 40px !important;
    font-size: 16px !important;
    font-weight: 700 !important;
    cursor: pointer !important;
    transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) !important;
    box-shadow: 0 8px 25px rgba(139, 92, 246, 0.3) !important;
    position: relative;
    overflow: hidden !important;
}

.gradio-button::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    transition: left 0.5s !important;
}

.gradio-button:hover::before {
    left: 100%;
}

.gradio-button:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 15px 40px rgba(139, 92, 246, 0.5) !important;
}

.gradio-button:active {
    transform: translateY(-1px) !important;
}

/* Loading Animation */
.gradio-spinner {
    border: 3px solid rgba(165, 139, 250, 0.3) !important;
    border-top: 3px solid #8b5cf6 !important;
    border-radius: 50% !important;
    animation: spin 1s linear infinite !important;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

/* Status Messages */
.status-loading {
    background: rgba(139, 92, 246, 0.2) !important;
    border-left: 4px solid #8b5cf6 !important;
    padding: 15px !important;
    border-radius: 10px !important;
    color: rgba(255, 255, 255, 0.9) !important;
    animation: pulse-status 2s ease-in-out infinite;
}

@keyframes pulse-status {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.7; }
}

/* Audio Output */
.gradio-audio {
    background: rgba(255, 255, 255, 0.08) !important;
    border: 1px solid rgba(165, 139, 250, 0.3) !important;
    border-radius: 15px !important;
    padding: 20px !important;
    backdrop-filter: blur(10px) !important;
    transition: all 0.3s ease !important;
}

.gradio-audio:hover {
    background: rgba(255, 255, 255, 0.12) !important;
    border: 1px solid rgba(139, 92, 246, 0.5) !important;
    box-shadow: 0 0 30px rgba(139, 92, 246, 0.2) !important;
}

/* Image Display */
.gradio-image {
    background: rgba(255, 255, 255, 0.08) !important;
    border: 1px solid rgba(165, 139, 250, 0.3) !important;
    border-radius: 15px !important;
    padding: 20px !important;
    backdrop-filter: blur(10px) !important;
}

/* Text Output */
.gradio-textbox textarea {
    background: rgba(255, 255, 255, 0.08) !important;
    border: 1px solid rgba(165, 139, 250, 0.3) !important;
    color: rgba(255, 255, 255, 0.9) !important;
    border-radius: 15px !important;
    padding: 20px !important;
    backdrop-filter: blur(10px) !important;
}

/* Row and Column */
.gradio-row {
    gap: 20px !important;
}

.gradio-column {
    gap: 15px !important;
}

/* Label Styling */
.gradio-label label {
    color: rgba(255, 255, 255, 0.95) !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    margin-bottom: 8px !important;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* Emotion Indicator - Glow Effects */
.emotion-happy {
    background: rgba(234, 179, 8, 0.2) !important;
    border: 1px solid rgba(234, 179, 8, 0.5) !important;
    box-shadow: 0 0 20px rgba(234, 179, 8, 0.3) !important;
}

.emotion-sad {
    background: rgba(6, 182, 212, 0.2) !important;
    border: 1px solid rgba(6, 182, 212, 0.5) !important;
    box-shadow: 0 0 20px rgba(6, 182, 212, 0.3) !important;
}

.emotion-angry {
    background: rgba(239, 68, 68, 0.2) !important;
    border: 1px solid rgba(239, 68, 68, 0.5) !important;
    box-shadow: 0 0 20px rgba(239, 68, 68, 0.3) !important;
}

.emotion-calm {
    background: rgba(34, 197, 94, 0.2) !important;
    border: 1px solid rgba(34, 197, 94, 0.5) !important;
    box-shadow: 0 0 20px rgba(34, 197, 94, 0.3) !important;
}

/* Scrollbar */
::-webkit-scrollbar {
    width: 10px;
}

::-webkit-scrollbar-track {
    background: rgba(255, 255, 255, 0.05);
}

::-webkit-scrollbar-thumb {
    background: rgba(139, 92, 246, 0.4);
    border-radius: 10px;
}

::-webkit-scrollbar-thumb:hover {
    background: rgba(139, 92, 246, 0.7);
}

/* Animations for elements */
.fade-in {
    animation: fadeInElement 0.6s ease-out forwards;
    opacity: 0;
}

@keyframes fadeInElement {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Header styling */
.header-text {
    color: rgba(255, 255, 255, 0.95) !important;
    text-align: center !important;
    margin: 20px 0 !important;
    font-size: 18px !important;
}

/* Info card style */
.info-card {
    background: rgba(139, 92, 246, 0.1) !important;
    border: 2px solid rgba(139, 92, 246, 0.3) !important;
    border-radius: 15px !important;
    padding: 20px !important;
    color: rgba(255, 255, 255, 0.9) !important;
}


/* SIDEBAR */
#sidebar {
    position: fixed;
    left: -260px;
    top: 0;
    width: 260px;
    height: 100%;
    background: rgba(15, 23, 42, 0.95);
    backdrop-filter: blur(20px);
    border-right: 1px solid rgba(139, 92, 246, 0.3);
    padding-top: 60px;
    transition: 0.4s;
    z-index: 2000;
}

#sidebar a {
    display: block;
    padding: 15px 25px;
    color: white;
    text-decoration: none;
    font-weight: 600;
}

#menuBtn {
    position: fixed;
    top: 20px;
    left: 20px;
    font-size: 24px;
    background: #8b5cf6;
    color: white;
    border: none;
    padding: 10px 14px;
    border-radius: 8px;
    cursor: pointer;
    z-index: 2100;
}

"""


# 🎨 Build the UI
with gr.Blocks(css=custom_css, theme=gr.themes.Soft()) as demo:
    
        # 🔐 LOGIN PAGE
    with gr.Column(visible=True) as login_page:
        gr.Markdown("# 🔐 Login to AI Emotional Music Studio")

        user_box = gr.Textbox(label="Username")
        pass_box = gr.Textbox(label="Password", type="password")

        login_btn = gr.Button("Login")
        register_btn = gr.Button("Register")

        login_status = gr.Textbox(label="Status", interactive=False)

    # 🎵 MUSIC PAGE (initially hidden)
    with gr.Column(visible=False) as music_page:

        gr.HTML("""
        <button id="menuBtn">☰</button>

        <div id="sidebar">
            <a href="#" onclick="refreshHistory()">📜 History</a>
            <a href="#" onclick="logoutUser()">🚪 Logout</a>
            <a href="#" onclick="goLogin()">🔙 Back to Login</a>
        </div>

        <script>
            function toggleSidebar() {
                let sb = document.getElementById("sidebar");
                sb.style.left = sb.style.left === "0px" ? "-260px" : "0px";
            } 
            document.getElementById("menuBtn").onclick = toggleSidebar;

            function goLogin(){
                window.location.reload();
            }

            function logoutUser(){
                window.location.reload();
            }

            function refreshHistory(){
                console.log("History refresh triggered");
            }
        </script>
        """)


        # Title
        gr.HTML("""
        <div style="text-align: center; margin-bottom: 30px;">
            <h1 style="background: linear-gradient(135deg, #8b5cf6, #ec4899, #06b6d4, #8b5cf6); 
                   background-size: 300% 300%; 
                   -webkit-background-clip: text; 
                   -webkit-text-fill-color: transparent;
                   background-clip: text;
                   font-size: 3em;
                   font-weight: 900;
                   margin: 0;
                   animation: gradient-shift 8s ease infinite;
                   letter-spacing: 2px;
                   text-shadow: 0 0 30px rgba(139, 92, 246, 0.3);">
            🎶 AI EMOTIONAL MUSIC STUDIO 🎶
            </h1>
            <p style="color: rgba(255, 255, 255, 0.8); font-size: 1.1em; margin-top: 10px; letter-spacing: 1px;">
                ✨ Emotion → AI Intelligence → Your Music ✨
            </p>
        </div>
        """)
    
        with gr.Row():
            with gr.Column(scale=2):
            # Input Section
                gr.HTML("<h3 style='color: rgba(255, 255, 255, 0.95); margin-bottom: 20px;'>🎭 Express Your Feelings</h3>")
            
                prompt_input = gr.Textbox(
                    label="💭 Describe Your Emotions",
                    placeholder="e.g., I feel calm but a little nostalgic, like watching sunset over mountains...",
                    lines=4,
                    elem_classes="glass-card"
                )
            
            with gr.Row():
                mood_dropdown = gr.Dropdown(
                    ["Cinematic", "Chill", "Happy", "Sad", "Epic", "Lo-fi", "Ambient", "Uplifting", "Dark", "Ethereal"],
                    label="🎵 Music Style",
                    value="Cinematic",
                    elem_classes="glass-card"
                )
                
                genre_dropdown = gr.Dropdown(
                    ["Orchestral", "Electronic", "Piano", "Rock", "Pop", "Jazz", "Ambient", "Indie", "Classical", "Synthwave"],
                    label="🎼 Music Genre",
                    value="Orchestral",
                    elem_classes="glass-card"
                )
            
            duration_slider = gr.Slider(
                5, 30, step=1, value=8,
                label="⏱️ Music Duration (seconds)",
                elem_classes="glass-card"
            )
            
            submit_btn = gr.Button("🚀 Generate AI Music", variant="primary", size="lg", scale=2)
        
        with gr.Column(scale=1):
            gr.HTML("""
            <div style='background: rgba(139, 92, 246, 0.1); 
                        border: 2px solid rgba(139, 92, 246, 0.3);
                        border-radius: 15px;
                        padding: 20px;
                        backdrop-filter: blur(10px);'>
                <h3 style='color: #8b5cf6; margin-top: 0;'>🤖 AI Pipeline</h3>
                <div style='color: rgba(255, 255, 255, 0.9); line-height: 2.2;'>
                    ✓ Emotion Detection<br>
                    ✓ Prompt Intelligence<br>
                    ✓ Music Generation<br>
                    ✓ Audio Analysis<br>
                    ✓ Smart Recommendation<br>
                    ✓ Real-time Visualization
                </div>
            </div>
            """)
            
            gr.HTML("<br>")
            
            history_box = gr.Textbox(
                label="📊 Mood History",
                value=get_history(),
                interactive=False,
                elem_classes="glass-card"
            )

            refresh_btn = gr.Button("🔄 Refresh History", elem_classes="glass-card",scale=2,size="small")
            refresh_btn.click(load_history, outputs=history_box)

    
        # Loading Status
        gr.HTML("<br>")
        status_text = gr.HTML("")
    
        # Output Section
        gr.HTML("""
        <div style='margin: 30px 0;'>
            <h3 style='color: rgba(255, 255, 255, 0.95); margin-bottom: 20px;'>🎵 Your Generated Music</h3>
        </div>
        """)
    
        with gr.Row():
            audio_output = gr.Audio(
                label="🎵 Full Music Track",
                elem_classes="glass-card",
                type="filepath"
            )
            melody_output = gr.Audio(
                label="🎹 Melody Only",
                elem_classes="glass-card",
                type="filepath"
            )
            beat_output = gr.Audio(
                label="🥁 Beats Only",
                elem_classes="glass-card",
                type="filepath"
            )
    
        gr.HTML("<br>")
    
        with gr.Row():
            waveform_output = gr.Image(
                label="📊 AI Waveform Analysis",
                elem_classes="glass-card"
            )
        
            info_output = gr.Textbox(
                label="📈 AI Analysis Report",
                lines=12,
                interactive=False,
                elem_classes="glass-card"
            )
    
        # Footer
        gr.HTML("""
            <div style='margin-top: 40px; padding: 20px; text-align: center; 
                    border-top: 1px solid rgba(165, 139, 250, 0.2);'>
            <p style='color: rgba(255, 255, 255, 0.7); font-size: 0.9em;'>
                🎨 Made with ❤️ using Advanced AI + Emotion Intelligence<br>
                Your emotions deserve beautiful music ✨
            </p>
            </div>
        """)
    
        # Click Handler with Status Updates
        def generate_with_status(prompt, mood, genre, duration):
            yield "🔍 Analyzing your emotions...", None, None, None, None, None
            yield "🎼 Designing melody pattern...", None, None, None, None, None
            yield "🥁 Adding rhythm structure...", None, None, None, None, None
            yield "🎧 Finalizing mix...", None, None, None, None, None
        
            # Run actual generation
            audio, melody, beat, waveform, info = process(prompt, mood, genre, duration)
        
            yield f"""
        <div style='background: rgba(34, 197, 94, 0.2); 
                    border: 2px solid rgba(34, 197, 94, 0.5);
                    border-radius: 15px;
                    padding: 15px;
                    color: rgba(34, 197, 94, 0.9);
                    backdrop-filter: blur(10px);
                    animation: pulse-status 2s ease-in-out infinite;'>
            ✅ Music Generated Successfully!
        </div>
        """, audio, melody, beat, waveform, info
    
        submit_btn.click(
            generate_with_status,
            inputs=[prompt_input, mood_dropdown, genre_dropdown, duration_slider],
            outputs=[status_text, audio_output, melody_output, beat_output, waveform_output, info_output]
        )

    login_btn.click(
        login_user,
        inputs=[user_box, pass_box],
        outputs=[login_status, login_page, music_page]
    )

    register_btn.click(
        register_user,
        inputs=[user_box, pass_box],
        outputs=[login_status]
    )


if __name__ == "__main__":
    demo.queue()
    demo.launch(
        theme=gr.themes.Soft(primary_hue="purple"),
        share=False,
        show_error=True
    ) 