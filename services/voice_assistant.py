
from io import BytesIO
from gtts import gTTS


# Supported speech languages
LANGUAGE_CODES = {
    "English": "en",
    "Telugu": "te",
    "Hindi": "hi",
    "Tamil": "ta",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Bengali": "bn",
    "Marathi": "mr",
    "Gujarati": "gu",
    "Punjabi": "pa",
    "Urdu": "ur",
}


def get_language_code(language):
    """Return the speech language code."""

    if language not in LANGUAGE_CODES:
        raise ValueError(
            f"Unsupported language: {language}"
        )

    return LANGUAGE_CODES[language]


def generate_speech(text, language="English"):
    """
    Convert important app information into speech.

    Returns MP3 audio bytes.
    Requires an internet connection.
    """

    if not text or not text.strip():
        raise ValueError(
            "There is no text available to read."
        )

    language_code = get_language_code(language)

    try:
        speech = gTTS(
            text=text,
            lang=language_code,
            slow=False
        )

        audio_buffer = BytesIO()

        speech.write_to_fp(audio_buffer)

        audio_buffer.seek(0)

        return audio_buffer.getvalue()

    except Exception as error:
        raise RuntimeError(
            f"Voice generation failed: {error}"
        )


def get_supported_languages():
    """Return the available speech languages."""

    return list(LANGUAGE_CODES.keys())
