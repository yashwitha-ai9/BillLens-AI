
import streamlit as st

from services.voice_assistant import generate_speech


def render_voice_controls(text, language="English", key="voice"):
    """
    Reusable voice controls for BillLens AI.

    Reads only the short summary passed to this function.
    """

    if not st.session_state.get("voice_enabled", True):
        return

    if not text or not text.strip():
        return

    audio_key = f"{key}_audio"
    error_key = f"{key}_error"

    if audio_key not in st.session_state:
        st.session_state[audio_key] = None

    if error_key not in st.session_state:
        st.session_state[error_key] = None

    col1, col2, col3 = st.columns(3)

    with col1:
        listen = st.button(
            "🔊 Listen",
            key=f"{key}_listen",
            use_container_width=True
        )

    with col2:
        stop = st.button(
            "⏹ Stop",
            key=f"{key}_stop",
            use_container_width=True
        )

    with col3:
        replay = st.button(
            "🔁 Replay",
            key=f"{key}_replay",
            use_container_width=True
        )

    if listen or replay:
        try:
            with st.spinner("Preparing audio..."):
                audio = generate_speech(text, language)

            st.session_state[audio_key] = audio
            st.session_state[error_key] = None

        except Exception as error:
            st.session_state[audio_key] = None
            st.session_state[error_key] = str(error)

    if stop:
        st.session_state[audio_key] = None
        st.session_state[error_key] = None

    if st.session_state[error_key]:
        st.warning(
            "Voice playback is unavailable. "
            "Please check your internet connection."
        )

    if st.session_state[audio_key]:
        st.audio(
            st.session_state[audio_key],
            format="audio/mp3"
        )
