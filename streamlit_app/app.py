"""
app.py
------
Entry point for the Bahi-Khata AI Streamlit application.

Module responsibilities:
  config          → app-wide constants & env vars
  api_client      → all HTTP calls to the NestJS backend
  session         → Streamlit session-state management
  ui_components   → reusable rendering helpers
  auth_page       → TOTP login flow (phone → QR scan → verify)
  cookie_session  → browser-cookie persistence (survives page refreshes)

Authentication lifecycle:
  1. On every page load, cookie_session.restore_session_from_cookie()
     is called. If a valid server-side token is found in the cookie,
     the user is silently re-authenticated — no login screen needed.
  2. If no valid cookie, auth_page.render_login() shows the TOTP flow.
  3. On sign-out, cookie_session.clear_session_cookie() invalidates
     the server token and removes the browser cookie.

To run:
    docker compose up --build

Author : Gagandeep Singh
"""

import streamlit as st
from audio_recorder_streamlit import audio_recorder

import session
from session import format_transaction_message
import api_client
from api_client import BackendError
from auth_page import render_login
from cookie_session import restore_session_from_cookie
from ui_components import (
    inject_styles,
    render_header,
    render_example_prompts,
    render_sidebar,
    render_chat_history,
    render_user_message,
    render_transaction_pill,
)

# ── Page configuration ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Bahi-Khata AI",
    page_icon="📓",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_styles()

# ── Step 1: Try to restore session from browser cookie ─────────────────────────
# If the cookie contains a valid server-side token the user is silently
# re-authenticated and we skip the login screen entirely.
restore_session_from_cookie()

# ── Step 2: Show login screen if not yet authenticated ─────────────────────────
# render_login() calls st.stop() internally until auth completes.
render_login()

# ── From this point on the user is authenticated ───────────────────────────────
phone_number: str = st.session_state.phone

# ── Sidebar ────────────────────────────────────────────────────────────────────
render_sidebar(st.session_state.get("history", []), phone_number)

# ── Initialise per-phone session (messages, history) ──────────────────────────
session.init_session(phone_number)

# ── Page header ────────────────────────────────────────────────────────────────
render_header()

# ── Empty-state example prompts ────────────────────────────────────────────────
if not st.session_state.messages:
    render_example_prompts()

# ── Chat history ───────────────────────────────────────────────────────────────
render_chat_history(st.session_state.messages)

# ── Input row: [🎙️ mic] [──── chat input ────] ────────────────────────────────
mic_col, input_col = st.columns([1, 11])

with mic_col:
    st.write("")  # vertical alignment nudge
    audio_bytes = audio_recorder(
        text="",
        recording_color="#e83e8c",
        neutral_color="#6c6c6c",
        icon_size="lg",
    )

with input_col:
    prompt_obj = st.chat_input(
        "Type a transaction or ask a question…",
        accept_file="multiple",
        file_type=["png", "jpg", "jpeg", "wav", "mp3", "m4a"],
    )

# ── Audio deduplication ────────────────────────────────────────────────────────
submit_audio = False
if audio_bytes and st.session_state.get("last_audio") != audio_bytes:
    st.session_state.last_audio = audio_bytes
    submit_audio = True

# ── Nothing submitted — stop here ─────────────────────────────────────────────
if not (prompt_obj or submit_audio):
    st.stop()

user_text      = getattr(prompt_obj, "text", "") or "" if prompt_obj else ""
uploaded_files = getattr(prompt_obj, "files", []) or [] if prompt_obj else []
display_text   = user_text or "🎤 Voice message"

# ── Render user bubble ─────────────────────────────────────────────────────────
session.add_user_message(display_text)
render_user_message(display_text, uploaded_files)

# ── Call backend & render assistant response ───────────────────────────────────
with st.chat_message("assistant"):
    with st.spinner("Thinking…"):
        try:
            image_payload = None
            audio_payload = None

            if uploaded_files:
                uf = uploaded_files[0]
                image_payload = (uf.name, uf.getvalue(), uf.type)

            if submit_audio and audio_bytes:
                audio_payload = ("audio.wav", audio_bytes, "audio/wav")

            res_data = api_client.send_message(
                phone_number=phone_number,
                message=user_text,
                image_file=image_payload,
                audio_file=audio_payload,
            )

            response_type = res_data.get("type")

            if response_type == "record_transaction":
                tx  = res_data.get("data", {})
                msg = format_transaction_message(tx)
                st.markdown(msg)
                render_transaction_pill(tx.get("type", "unknown"))
                session.add_assistant_transaction(tx)
                st.rerun()

            elif response_type == "query_answer":
                answer = res_data.get("message", "")
                st.markdown(answer)
                session.add_assistant_text(answer)

            else:
                err = res_data.get("message", str(res_data))
                st.error(f"Unexpected response: {err}")

        except BackendError as e:
            st.error(f"Backend error {e.status_code}: {e.body}")

        except api_client.requests.exceptions.ConnectionError:
            st.error(
                "⚠️ Cannot reach the backend. "
                "Make sure all services are running: `docker compose up`"
            )
