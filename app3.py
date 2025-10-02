import streamlit as st
import whisper
import pyttsx3
import tempfile
from deep_translator import GoogleTranslator
import speech_recognition as sr
import os

# -----------------------------
# Supported target languages
# -----------------------------
LANGUAGES = {
    'English': 'en',
    'Hindi': 'hi',
    'Marathi': 'mr',
    'Tamil': 'ta',
    'Telugu': 'te',
    'Bengali': 'bn',
    'Gujarati': 'gu',
    'Punjabi': 'pa',
    'Kannada': 'kn',
    'Malayalam': 'ml',
    'French': 'fr',
    'Spanish': 'es',
    'Japanese': 'ja',
    'German': 'de',
    'Chinese (Simplified)': 'zh-cn',
    'Russian': 'ru'
}

# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="FFmpeg-Free Whisper Translator", layout="centered")
st.title("🎤 Whisper Voice Translator (No FFmpeg)")
st.write("WAV-only Audio → Auto Detect → Translate → Speech")

# Sidebar target language selection
st.sidebar.header("Settings")
dest_lang = st.sidebar.selectbox(
    "Target Language",
    list(LANGUAGES.keys()),
    index=list(LANGUAGES.keys()).index('English')
)
dest_lang_code = LANGUAGES[dest_lang]

# Load Whisper model
@st.cache_resource
def load_whisper():
    return whisper.load_model("small")

model = load_whisper()

# Initialize pyttsx3
engine = pyttsx3.init()

# -----------------------------
# Helper Functions
# -----------------------------
def translate_text(text, target_lang):
    try:
        return GoogleTranslator(source='auto', target=target_lang).translate(text)
    except Exception as e:
        st.error(f"Translation failed: {e}")
        return text

def speak_text(text):
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        st.error(f"TTS failed: {e}")

# -----------------------------
# Option 1: MIC input
# -----------------------------
st.header("🎤 Speak into Microphone")
if st.button("Record from Microphone"):
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    st.info("Listening... Speak clearly.")

    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio_data = recognizer.listen(source, timeout=5, phrase_time_limit=15)

    # Save audio to WAV file for Whisper
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = tmp.name
        with open(tmp_path, "wb") as f:
            f.write(audio_data.get_wav_data())

    try:
        result = model.transcribe(tmp_path, language=None)
        text = result['text']
        detected_lang = result['language']
        st.success(f"📝 Recognized Text: {text}")
        st.info(f"Detected Language: {detected_lang}")

        translated_text = translate_text(text, dest_lang_code)
        st.info(f"🌐 Translated Text: {translated_text}")

        speak_text(translated_text)
    except Exception as e:
        st.error(f"Error during transcription: {e}")
    finally:
        os.remove(tmp_path)  # Clean up temp WAV

# -----------------------------
# Option 2: Upload WAV File Only
# -----------------------------
st.header("Upload WAV Audio File")
uploaded_file = st.file_uploader("Upload audio (WAV only)", type=["wav"])

if uploaded_file is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    try:
        result = model.transcribe(tmp_path, language=None)
        text = result['text']
        detected_lang = result['language']
        st.success(f"📝 Recognized Text: {text}")
        st.info(f"Detected Language: {detected_lang}")

        translated_text = translate_text(text, dest_lang_code)
        st.info(f"🌐 Translated Text: {translated_text}")

        speak_text(translated_text)
    except Exception as e:
        st.error(f"Error processing audio: {e}")
    finally:
        os.remove(tmp_path)

# -----------------------------
# Option 3: Manual Text Input
# -----------------------------
st.header("Or Enter Text Manually")
user_text = st.text_area("Enter text here")

if st.button("Translate Text"):
    if user_text.strip():
        translated_text = translate_text(user_text, dest_lang_code)
        st.success(f"🌐 Translated Text: {translated_text}")
        speak_text(translated_text)
    else:
        st.warning("Please enter some text.")
