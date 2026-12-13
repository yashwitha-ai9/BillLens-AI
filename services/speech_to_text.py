import io
import speech_recognition as sr

LANGUAGE_CODES = {
    "English": "en-IN",
    "Hindi": "hi-IN",
    "Telugu": "te-IN",
    "Tamil": "ta-IN",
    "Kannada": "kn-IN",
    "Malayalam": "ml-IN",
    "Bengali": "bn-IN",
    "Marathi": "mr-IN",
    "Gujarati": "gu-IN",
    "Punjabi": "pa-IN",
    "Urdu": "ur-IN",
}


def transcribe_audio(audio_file, language="English"):
    language_code = LANGUAGE_CODES.get(language, "en-IN")
    recognizer = sr.Recognizer()

    try:
        audio_bytes = audio_file.getvalue()

        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            audio_data = recognizer.record(source)

        return recognizer.recognize_google(
            audio_data,
            language=language_code
        )

    except sr.UnknownValueError:
        return None

    except sr.RequestError:
        raise RuntimeError(
            "Speech recognition is temporarily unavailable. "
            "Please try again or type your question."
        )
