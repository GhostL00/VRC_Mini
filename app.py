import streamlit as st
import speech_recognition as sr
from deep_translator import GoogleTranslator
from gtts import gTTS
import os
from pydub import AudioSegment
from pydub.playback import play

# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="Voice Translator", page_icon="🎤", layout="centered")

st.title("🎤 Voice Translator with Streamlit")
st.write("Convert speech → text → translate → speech")

# Sidebar for language settings
st.sidebar.header("⚙️ Settings")
src_lang = st.sidebar.text_input("Source language code", value="hi")  # Hindi default
dest_lang = st.sidebar.text_input("Target language code", value="en")  # English default

st.sidebar.info("Examples:\n- English = en\n- Hindi = hi\n- French = fr\n- Spanish = es\n- Japanese = ja")

# -----------------------------
# Option 1: Upload audio file
# -----------------------------
st.header("Upload Audio File")
uploaded_file = st.file_uploader("Upload an audio file (wav, mp3, ogg, m4a)", type=["wav", "mp3", "ogg", "m4a"])

if uploaded_file is not None:
    # Save uploaded file temporarily
    with open("temp_audio", "wb") as f:
        f.write(uploaded_file.read())

    # Convert audio to wav for recognition
    try:
        audio = AudioSegment.from_file("temp_audio")
        audio.export("temp.wav", format="wav")

        # Recognize speech
        recognizer = sr.Recognizer()
        with sr.AudioFile("temp.wav") as source:
            audio_data = recognizer.record(source)
            try:
                text = recognizer.recognize_google(audio_data, language=src_lang)
                st.success(f"📝 Recognized Text: {text}")
            except sr.UnknownValueError:
                st.error("Could not understand audio")
                text = ""
            except sr.RequestError as e:
                st.error(f"Speech recognition error: {e}")
                text = ""
    except Exception as e:
        st.error(f"Audio processing failed: {e}")
        text = ""

    # Translate recognized text
    if text:
        try:
            translated_text = GoogleTranslator(source=src_lang, target=dest_lang).translate(text)
            st.info(f"🌐 Translated Text: {translated_text}")

            # Convert to speech
            tts = gTTS(translated_text, lang=dest_lang)
            tts.save("output.mp3")
            audio_file = open("output.mp3", "rb")
            st.audio(audio_file.read(), format="audio/mp3")
        except Exception as e:
            st.error(f"Translation failed: {e}")

# -----------------------------
# Option 2: Enter text manually
# -----------------------------
st.header("Or Enter Text Manually")
user_text = st.text_area("Enter text to translate")

if st.button("Translate Text"):
    if user_text.strip():
        try:
            translated_text = GoogleTranslator(source=src_lang, target=dest_lang).translate(user_text)
            st.success(f"🌐 Translated Text: {translated_text}")

            # Text-to-speech
            tts = gTTS(translated_text, lang=dest_lang)
            tts.save("output_text.mp3")
            audio_file = open("output_text.mp3", "rb")
            st.audio(audio_file.read(), format="audio/mp3")
        except Exception as e:
            st.error(f"Translation failed: {e}")
    else:
        st.warning("Please enter some text.")
