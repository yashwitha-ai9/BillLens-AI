
import streamlit as st
import pandas as pd
import hashlib
import re

from io import BytesIO
from pathlib import Path

from services.bill_extractor import (
    extract_text_from_pdf,
    extract_bill_details
)

from services.bill_comparator import (
    compare_bill_details,
    generate_explanation
)

from services.bill_validator import validate_bill
from services.history_manager import save_comparison

from services.adaption_ai import (
    generate_ai_explanation,
    investigate_bill_charges,
    answer_bill_question
)

from services.speech_to_text import transcribe_audio
from services.voice_assistant import generate_speech


# =====================================================
# VOICE HELPERS
# =====================================================

def clean_voice_text(text, max_chars=2500):
    """Clean AI Markdown output before text-to-speech."""

    if not text:
        return ""

    text = str(text)

    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"`([^`]*)`", r"\1", text)

    text = re.sub(r"^\s*#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    text = re.sub(r"__(.*?)__", r"\1", text)
    text = re.sub(r"_(.*?)_", r"\1", text)

    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)

    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+[.)]\s+", "", text, flags=re.MULTILINE)

    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text[:max_chars]


def render_section_voice(section_name, text_to_read):
    """
    Generate and display audio for one selected section.
    Audio is generated only when its Listen button is clicked.
    """

    if not st.session_state.get("voice_enabled", False):
        return

    if not text_to_read or not str(text_to_read).strip():
        return

    language = st.session_state.get("language", "English")

    spoken_text = clean_voice_text(
        text_to_read,
        max_chars=2500
    )

    if not spoken_text:
        return

    audio_hash = hashlib.sha256(
        f"{language}|{spoken_text}".encode("utf-8")
    ).hexdigest()

    audio_store = st.session_state.setdefault(
        "section_voice_audio",
        {}
    )

    section_key = re.sub(
        r"[^a-zA-Z0-9_]",
        "_",
        section_name
    )

    if st.button(
        f"🔊 Listen: {section_name}",
        key=f"listen_{section_key}",
        use_container_width=True
    ):

        try:
            with st.spinner(
                f"Preparing {section_name} audio..."
            ):

                audio_bytes = generate_speech(
                    spoken_text,
                    language
                )

            if audio_bytes:

                audio_store[section_name] = {
                    "hash": audio_hash,
                    "audio": audio_bytes
                }

                st.session_state["section_voice_audio"] = audio_store

                st.success(
                    "Audio is ready. Press Play to listen."
                )

            else:

                st.warning(
                    "Audio could not be generated. Please try again."
                )

        except Exception as error:

            st.error(
                f"Voice generation failed: {error}"
            )

    saved_audio = audio_store.get(section_name)

    if (
        saved_audio
        and saved_audio.get("hash") == audio_hash
    ):

        st.audio(
            saved_audio["audio"],
            format="audio/mp3"
        )


# =====================================================
# MAIN PAGE
# =====================================================

def render_page():

    st.title("📊 Electricity Bill Comparison")

    st.write(
        "Upload two electricity bills to understand changes "
        "in your consumption and charges."
    )

    st.info(
        "For accurate results, upload readable text-based PDF bills. "
        "Please verify extracted values against the originals."
    )

    # =========================================
    # PAGE INTRODUCTION VOICE
    # =========================================

    render_section_voice(
        "Comparison Introduction",
        """
        Welcome to BillLens AI electricity bill comparison.
        Upload your previous and current electricity bills
        or select Try Demo with Sample Bills to explore
        how BillLens AI compares electricity usage and charges.
        """
    )

    # =========================================
    # DEMO MODE
    # =========================================

    if st.button(
        "✨ Try Demo with Sample Bills",
        use_container_width=True
    ):

        sample_dir = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "sample_bills"
        )

        previous_path = (
            sample_dir / "BillLens_Sample_Previous_Bill.pdf"
        )

        current_path = (
            sample_dir / "BillLens_Sample_Current_Bill.pdf"
        )

        if previous_path.exists() and current_path.exists():

            st.session_state["demo_previous_bytes"] = (
                previous_path.read_bytes()
            )

            st.session_state["demo_current_bytes"] = (
                current_path.read_bytes()
            )

            st.success(
                "Sample bills loaded! Processing them now..."
            )

            st.rerun()

        else:

            st.error(
                "Sample bills are missing from data/sample_bills."
            )

    # =========================================
    # BILL UPLOAD
    # =========================================

    previous_bytes_demo = st.session_state.get(
        "demo_previous_bytes"
    )

    current_bytes_demo = st.session_state.get(
        "demo_current_bytes"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Previous bill")

        previous_bill = st.file_uploader(
            "Upload previous bill",
            type=["pdf"],
            key="comparison_previous"
        )

    with col2:

        st.subheader("Current bill")

        current_bill = st.file_uploader(
            "Upload current bill",
            type=["pdf"],
            key="comparison_current"
        )

    # =========================================
    # LOAD DEMO BILLS
    # =========================================

    if previous_bytes_demo and current_bytes_demo:

        st.success(
            "🎯 Demo Mode Active — Synthetic November and "
            "December 2026 electricity bills are loaded."
        )

        previous_bill = BytesIO(previous_bytes_demo)
        current_bill = BytesIO(current_bytes_demo)

    # =========================================
    # PROCESS BILLS
    # =========================================

    if previous_bill and current_bill:

        try:

            previous_bytes = previous_bill.getvalue()
            current_bytes = current_bill.getvalue()

            comparison_id = hashlib.sha256(
                previous_bytes + current_bytes
            ).hexdigest()

            previous_text = extract_text_from_pdf(
                BytesIO(previous_bytes)
            )

            current_text = extract_text_from_pdf(
                BytesIO(current_bytes)
            )

            previous_details = extract_bill_details(
                previous_text
            )

            current_details = extract_bill_details(
                current_text
            )

            st.success(
                "Both bills processed successfully!"
            )

            # =====================================
            # BILL VALIDATION
            # =====================================

            st.subheader("🔍 Bill validation")

            for label, details in [
                ("Previous bill", previous_details),
                ("Current bill", current_details)
            ]:

                validation = validate_bill(details)

                st.markdown(
                    f"**{label} — {validation['status']}**"
                )

                for check in validation["checks"]:
                    st.success(check)

                for warning in validation["warnings"]:
                    st.warning(warning)

            # =====================================
            # EXTRACTED DETAILS
            # =====================================

            st.divider()

            st.subheader("Extracted bill details")

            left, right = st.columns(2)

            with left:

                st.write("Previous bill")
                st.json(previous_details)

            with right:

                st.write("Current bill")
                st.json(current_details)

            st.caption(
                "Automatically detected values. Verify them "
                "against your original bills."
            )

            # =====================================
            # COMPARISON
            # =====================================

            comparison = compare_bill_details(
                previous_details,
                current_details
            )

            # =====================================
            # SAVE HISTORY
            # =====================================

            if (
                st.session_state.get("last_saved_comparison")
                != comparison_id
            ):

                saved = save_comparison(
                    previous_details,
                    current_details,
                    comparison
                )

                if saved:

                    st.session_state.last_saved_comparison = (
                        comparison_id
                    )

                    st.toast(
                        "Comparison saved to Bill History."
                    )

            # =====================================
            # COMPARISON RESULTS
            # =====================================

            st.divider()

            st.subheader("📈 Comparison results")

            amount = comparison["amount"]
            units = comparison["units"]
            days = comparison["billing_days"]

            a, b, c = st.columns(3)

            if amount["difference"] is not None:

                percentage = amount.get(
                    "percentage_change"
                )

                a.metric(
                    "Bill amount change",
                    f"₹{amount['difference']:.2f}",
                    (
                        f"{percentage:+.2f}%"
                        if percentage is not None
                        else None
                    )
                )

            else:

                a.metric(
                    "Bill amount change",
                    "Unavailable"
                )

            if units["difference"] is not None:

                b.metric(
                    "Consumption change",
                    f"{units['difference']:.2f} units"
                )

            else:

                b.metric(
                    "Consumption change",
                    "Unavailable"
                )

            if days["difference"] is not None:

                c.metric(
                    "Billing days change",
                    f"{days['difference']:.0f} days"
                )

            else:

                c.metric(
                    "Billing days change",
                    "Unavailable"
                )

            # =====================================
            # CHARGE BREAKDOWN
            # =====================================

            st.divider()

            st.subheader(
                "💡 Where did your bill change?"
            )

            charge_fields = {
                "Energy charges": "energy_charges",
                "Fixed charges": "fixed_charges",
                "Other charges": "other_charges"
            }

            rows = []
            changes = []
            charge_changes = []

            for label, field in charge_fields.items():

                old = previous_details.get(field)
                new = current_details.get(field)

                if old is not None and new is not None:

                    difference = round(
                        new - old,
                        2
                    )

                    changes.append(difference)

                    charge_changes.append({
                        "charge": label,
                        "previous": old,
                        "current": new,
                        "difference": difference
                    })

                    rows.append({
                        "Charge": label,
                        "Previous": f"₹{old:.2f}",
                        "Current": f"₹{new:.2f}",
                        "Change": f"{difference:+.2f}"
                    })

                else:

                    charge_changes.append({
                        "charge": label,
                        "previous": old,
                        "current": new,
                        "difference": None
                    })

                    rows.append({
                        "Charge": label,
                        "Previous": "Unavailable",
                        "Current": "Unavailable",
                        "Change": "Cannot compare"
                    })

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True
            )

            if len(changes) == len(charge_fields):

                identified_change = round(
                    sum(changes),
                    2
                )

                st.write(
                    f"Identified charge changes total: "
                    f"₹{identified_change:.2f}"
                )

                if amount["difference"] is not None:

                    unexplained = round(
                        amount["difference"] - identified_change,
                        2
                    )

                    if abs(unexplained) > 1:

                        st.warning(
                            f"₹{unexplained:.2f} of the bill change "
                            "is not explained by these components."
                        )

            else:

                st.warning(
                    "Some charge components could not be compared."
                )

            # =====================================
            # BASIC EXPLANATION
            # =====================================

            st.divider()

            st.subheader("What does this mean?")

            st.write(
                generate_explanation(comparison)
            )

            st.caption(
                "BillLens AI reports detected changes. "
                "It does not assume a cause without supporting bill data."
            )

            # =====================================
            # LANGUAGE SELECTION
            # =====================================

            selected_language = st.session_state.get(
                "language",
                "English"
            )

            ai_cache_key = (
                f"{comparison_id}_{selected_language}"
            )

            # =====================================
            # ADAPTION AI EXPLANATION
            # =====================================

            st.divider()

            st.subheader(
                "🤖 BillLens AI — Smart Bill Explanation"
            )

            if st.button(
                "✨ Generate AI explanation",
                type="primary",
                use_container_width=True
            ):

                with st.spinner(
                    "BillLens AI is analysing your bill changes..."
                ):

                    ai_result = generate_ai_explanation(
                        previous_details=previous_details,
                        current_details=current_details,
                        comparison=comparison,
                        charge_changes=charge_changes,
                        language=selected_language
                    )

                    st.session_state[
                        f"ai_explanation_{ai_cache_key}"
                    ] = ai_result

            saved_ai_result = st.session_state.get(
                f"ai_explanation_{ai_cache_key}"
            )

            if saved_ai_result:

                st.markdown(saved_ai_result)

                render_section_voice(
                    "Smart Bill Explanation",
                    saved_ai_result
                )

            else:

                st.caption(
                    "Generate an AI explanation to understand "
                    "your bill changes in simple language."
                )

            # =====================================
            # AI CHARGE INVESTIGATOR
            # =====================================

            st.divider()

            st.subheader(
                "🔎 AI Charge Investigator"
            )

            st.write(
                "Discover unusual charge changes, understand "
                "unexplained amounts, and learn what to verify."
            )

            investigation_cache_key = (
                f"charge_investigation_{ai_cache_key}"
            )

            if st.button(
                "🔍 Investigate charge changes",
                use_container_width=True
            ):

                with st.spinner(
                    "BillLens AI is checking unusual and "
                    "unexplained charge changes..."
                ):

                    investigation_result = investigate_bill_charges(
                        previous_details=previous_details,
                        current_details=current_details,
                        comparison=comparison,
                        charge_changes=charge_changes,
                        language=selected_language
                    )

                    st.session_state[
                        investigation_cache_key
                    ] = investigation_result

            saved_investigation = st.session_state.get(
                investigation_cache_key
            )

            if saved_investigation:

                st.markdown(saved_investigation)

                render_section_voice(
                    "AI Charge Investigator",
                    saved_investigation
                )

            else:

                st.caption(
                    "Run the investigation to find out which "
                    "charge changes deserve a closer look."
                )

            # =====================================
            # MULTILINGUAL AI BILL ASSISTANT
            # =====================================

            st.divider()

            st.subheader("💬 Ask BillLens AI")

            st.write(
                "Have questions about your electricity bills? "
                "Ask in your preferred language."
            )

            st.caption(
                f"Assistant language: {selected_language}"
            )

            chat_key = (
                f"bill_chat_{comparison_id}_{selected_language}"
            )

            if chat_key not in st.session_state:
                st.session_state[chat_key] = []

            # =====================================
            # DISPLAY CHAT HISTORY
            # =====================================

            for message in st.session_state[chat_key]:

                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

            # =====================================
            # SUGGESTED QUESTIONS
            # =====================================

            with st.expander("💡 Try asking these questions"):

                suggestions = [
                    "Why did my electricity bill increase?",
                    "What are other charges?",
                    "How much did my consumption increase?",
                    "What should I verify on my bill?"
                ]

                for suggestion in suggestions:

                    if st.button(
                        suggestion,
                        key=f"suggest_{comparison_id}_{suggestion}"
                    ):

                        st.session_state["bill_pending_question"] = (
                            suggestion
                        )

                        st.rerun()

            # =====================================
            # VOICE INPUT AND TRANSCRIPTION
            # =====================================

            st.markdown("#### 🎙️ Ask using your voice")

            st.caption(
                "Record your question in your selected language. "
                "The recording is sent to Google's speech-recognition "
                "service for transcription. Review the transcript "
                "before sending it to BillLens AI."
            )

            audio_key = (
                f"bill_voice_{comparison_id}_{selected_language}"
            )

            transcript_widget_key = (
                f"bill_transcript_editor_{comparison_id}_{selected_language}"
            )

            processed_audio_key = (
                f"bill_processed_audio_{comparison_id}_{selected_language}"
            )

            audio_file = st.audio_input(
                "Record your question",
                key=audio_key
            )

            if audio_file is not None:

                audio_hash = hashlib.sha256(
                    audio_file.getvalue()
                ).hexdigest()

                if (
                    st.session_state.get(processed_audio_key)
                    != audio_hash
                ):

                    try:

                        with st.spinner("Transcribing your voice..."):

                            transcript = transcribe_audio(
                                audio_file,
                                selected_language
                            )

                        st.session_state[processed_audio_key] = (
                            audio_hash
                        )

                        st.session_state[transcript_widget_key] = (
                            transcript or ""
                        )

                        if not transcript:

                            st.warning(
                                "Speech could not be recognized. "
                                "Please try recording again or type "
                                "your question."
                            )

                    except RuntimeError as error:

                        st.error(str(error))

            # =====================================
            # TRANSCRIPT REVIEW
            # =====================================

            edited_transcript = st.text_area(
                "Review or edit your voice transcript:",
                key=transcript_widget_key,
                height=100,
                placeholder="Your spoken question will appear here..."
            )

            voice_submit = st.button(
                "Send voice question",
                key=f"send_voice_{comparison_id}_{selected_language}"
            )

            # =====================================
            # TEXT INPUT
            # =====================================

            user_question = st.chat_input(
                "Or type a question about your electricity bills..."
            )

            pending_question = st.session_state.pop(
                "bill_pending_question",
                None
            )

            voice_question = None

            if voice_submit:

                voice_question = edited_transcript.strip()

                if not voice_question:

                    st.warning(
                        "Please record or enter a question first."
                    )

            question = (
                user_question
                or pending_question
                or voice_question
            )

            # =====================================
            # PROCESS USER QUESTION
            # =====================================

            if question:

                st.session_state[chat_key].append({
                    "role": "user",
                    "content": question
                })

                with st.chat_message("user"):
                    st.markdown(question)

                with st.chat_message("assistant"):

                    with st.spinner(
                        "BillLens AI is preparing your answer..."
                    ):

                        answer = answer_bill_question(
                            question=question,
                            previous_details=previous_details,
                            current_details=current_details,
                            comparison=comparison,
                            charge_changes=charge_changes,
                            language=selected_language,
                            chat_history=st.session_state[chat_key][:-1]
                        )

                    st.markdown(answer)

                st.session_state[chat_key].append({
                    "role": "assistant",
                    "content": answer
                })

            # =====================================
            # CLEAR CONVERSATION
            # =====================================

            if st.session_state[chat_key]:

                if st.button(
                    "🗑️ Clear conversation",
                    key=f"clear_chat_{comparison_id}"
                ):

                    st.session_state[chat_key] = []
                    st.rerun()

            # =====================================
            # LATEST BILLENS AI ANSWER VOICE
            # =====================================

            latest_chat_answer = None

            for message in reversed(st.session_state[chat_key]):

                if message.get("role") == "assistant":

                    latest_chat_answer = message.get("content")
                    break

            if latest_chat_answer:

                render_section_voice(
                    "Latest BillLens AI Answer",
                    latest_chat_answer
                )

            # =====================================
            # EXTRACTED PDF TEXT
            # =====================================

            with st.expander(
                "View extracted PDF text"
            ):

                st.write("Previous bill")

                st.text(
                    previous_text[:5000]
                )

                st.write("Current bill")

                st.text(
                    current_text[:5000]
                )

        except Exception as error:

            st.error(
                f"Could not compare bills: {error}"
            )

    elif previous_bill or current_bill:

        st.info(
            "Please upload both bills to compare them."
        )

    else:

        st.info(
            "Upload your previous and current electricity bills "
            "to get started."
        )
