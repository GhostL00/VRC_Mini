import streamlit as st
import speech_recognition as sr
from deep_translator import GoogleTranslator
from gtts import gTTS
import os
from pydub import AudioSegment
import tempfile

# Supported languages for dropdown
LANGUAGES = {
    'English': 'en',
    'Hindi': 'hi',
    'French': 'fr',
    'Spanish': 'es',
    'Japanese': 'ja',
    'German': 'de',
    'Chinese (Simplified)': 'zh-cn',
    'Russian': 'ru'
}

st.set_page_config(page_title="Voice Translator", page_icon="🎤", layout="centered")
st.title("🎤 Voice Translator with Streamlit")
st.write("Convert speech → text → translate → speech")

# Sidebar for language settings
st.sidebar.header("⚙️ Settings")
src_lang = st.sidebar.selectbox("Source Language", options=list(LANGUAGES.keys()), index=list(LANGUAGES.keys()).index('Hindi'))
dest_lang = st.sidebar.selectbox("Target Language", options=list(LANGUAGES.keys()), index=list(LANGUAGES.keys()).index('English'))

src_lang_code = LANGUAGES[src_lang]
dest_lang_code = LANGUAGES[dest_lang]

# -----------------------------
# Option 1: MIC input
# -----------------------------
st.header("🎤 Speak into Microphone")
if st.button("Record from Microphone"):
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    st.info("Listening... Please speak clearly into your microphone.")
    with mic as source:
        recognizer.adjust_for_ambient_noise(source)
        audio_data = recognizer.listen(source)
    try:
        text = recognizer.recognize_google(audio_data, language=src_lang_code)
        st.success(f"📝 Recognized Text: {text}")
        # Translate
        translated_text = GoogleTranslator(source=src_lang_code, target=dest_lang_code).translate(text)
        st.info(f"🌐 Translated Text: {translated_text}")
        # TTS
        tts = gTTS(translated_text, lang=dest_lang_code)
        tts.save("mic_output.mp3")
        audio_file = open("mic_output.mp3", "rb")
        st.audio(audio_file.read(), format="audio/mp3")
    except Exception as e:
        st.error(f"Error: {e}")

# -----------------------------
# Option 2: Upload audio file
# -----------------------------
st.header("Upload Audio File")
uploaded_file = st.file_uploader("Upload an audio file (wav, mp3, ogg, m4a)", type=["wav", "mp3", "ogg", "m4a"])

if uploaded_file is not None:
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    try:
        audio = AudioSegment.from_file(tmp_path)
        audio.export("temp.wav", format="wav")
        recognizer = sr.Recognizer()
        with sr.AudioFile("temp.wav") as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data, language=src_lang_code)
            st.success(f"📝 Recognized Text: {text}")
        translated_text = GoogleTranslator(source=src_lang_code, target=dest_lang_code).translate(text)
        st.info(f"🌐 Translated Text: {translated_text}")
        tts = gTTS(translated_text, lang=dest_lang_code)
        tts.save("file_output.mp3")
        audio_file = open("file_output.mp3", "rb")
        st.audio(audio_file.read(), format="audio/mp3")
    except Exception as e:
        st.error(f"Audio processing failed: {e}")

# -----------------------------
# Option 3: Enter text manually
# -----------------------------
st.header("Or Enter Text Manually")
user_text = st.text_area("Enter text to translate")

if st.button("Translate Text"):
    if user_text.strip():
        try:
            translated_text = GoogleTranslator(source=src_lang_code, target=dest_lang_code).translate(user_text)
            st.success(f"🌐 Translated Text: {translated_text}")
            tts = gTTS(translated_text, lang=dest_lang_code)
            tts.save("text_output.mp3")
            audio_file = open("text_output.mp3", "rb")
            st.audio(audio_file.read(), format="audio/mp3")
        except Exception as e:
            st.error(f"Translation failed: {e}")
    else:
        st.warning("Please enter some text.")
