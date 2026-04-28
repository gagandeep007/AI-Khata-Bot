"""
auth_page.py
------------
TOTP-based login flow for Bahi-Khata AI.

Two-step process:
  Step 1 — Phone number entry.
  Step 2a — New user: scan QR code with authenticator app, then enter code.
  Step 2b — Returning user: enter the 6-digit code directly.

Session keys managed here:
  st.session_state.authenticated  (bool)
  st.session_state.phone          (str)
  st.session_state.auth_step      ("phone" | "verify")
  st.session_state.qr_data_url    (str | None)  — only for new users
"""

import streamlit as st
import api_client
from api_client import BackendError
import cookie_session


def render_login() -> bool:
    """
    Render the login UI. Returns True once the user is authenticated.

    Designed to be called at the very top of app.py before any other UI;
    it calls st.stop() internally so the chat never renders for
    unauthenticated sessions.
    """
    if st.session_state.get("authenticated"):
        return True

    _inject_login_styles()

    step = st.session_state.get("auth_step", "phone")

    if step == "phone":
        _render_phone_step()
    elif step == "verify":
        _render_verify_step()

    st.stop()


# ── Step 1: Phone number ───────────────────────────────────────────────────────

def _render_phone_step() -> None:
    st.markdown(
        """
        <div class="login-card">
            <div class="login-icon">📓</div>
            <h1 class="login-title">Bahi-Khata AI</h1>
            <p class="login-sub">Your intelligent financial assistant</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("phone_form", clear_on_submit=False):
        phone = st.text_input(
            "Phone Number",
            placeholder="+919876543210",
            help="Enter in E.164 format, e.g. +919876543210",
        )
        submitted = st.form_submit_button("Continue →", use_container_width=True)

    if submitted:
        phone = phone.strip()
        if not phone:
            st.error("Please enter your phone number.")
            return

        with st.spinner("Setting up your account…"):
            try:
                result = api_client.setup_auth(phone)
                st.session_state.auth_phone    = phone
                st.session_state.auth_step     = "verify"
                st.session_state.qr_data_url   = result.get("qrCodeDataUrl")
                st.session_state.is_new_user   = result.get("isNewUser", False)
                st.rerun()
            except BackendError as e:
                st.error(f"Server error ({e.status_code}). Please try again.")
            except Exception:
                st.error("Cannot reach the server. Make sure Docker is running.")


# ── Step 2: Verify TOTP ────────────────────────────────────────────────────────

def _render_verify_step() -> None:
    phone       = st.session_state.get("auth_phone", "")
    is_new_user = st.session_state.get("is_new_user", False)
    qr_url      = st.session_state.get("qr_data_url")

    st.markdown(
        f"""
        <div class="login-card">
            <div class="login-icon">🔐</div>
            <h1 class="login-title">Verify Identity</h1>
            <p class="login-sub">{phone}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if is_new_user and qr_url:
        st.markdown("#### Step 1 — Scan this QR code with your authenticator app")
        st.markdown(
            "_Use **Google Authenticator**, **Authy**, or any TOTP-compatible app._",
        )
        col_qr, _ = st.columns([1, 2])
        with col_qr:
            st.image(qr_url, caption="Scan to set up Bahi-Khata AI", use_container_width=True)
        st.markdown("#### Step 2 — Enter the 6-digit code")
    else:
        st.markdown(
            "Open your authenticator app and enter the 6-digit code for **Bahi-Khata AI**."
        )

    with st.form("verify_form", clear_on_submit=True):
        token = st.text_input(
            "Verification Code",
            max_chars=6,
            placeholder="123456",
            help="Enter the current 6-digit TOTP code from your authenticator app.",
        )
        col_verify, col_back = st.columns([3, 1])
        with col_verify:
            verify_btn = st.form_submit_button("Verify & Sign In", use_container_width=True)
        with col_back:
            back_btn = st.form_submit_button("← Back", use_container_width=True)

    if back_btn:
        st.session_state.auth_step = "phone"
        st.rerun()

    if verify_btn:
        code = token.strip()
        if len(code) != 6 or not code.isdigit():
            st.error("Please enter a valid 6-digit numeric code.")
            return

        with st.spinner("Verifying…"):
            try:
                result = api_client.verify_auth(phone, code)
                if result.get("success"):
                    # Mint a persistent server-side session token
                    session_data = api_client.create_session(phone)
                    # Persist token in browser cookie so refreshes don’t log out
                    cookie_session.save_session_to_cookie(phone, session_data["token"])
                    st.session_state.auth_step = "phone"   # reset for next logout
                    st.success("✅ Verified! Loading your ledger…")
                    st.rerun()
                else:
                    st.error(result.get("message", "Invalid code. Try again."))
            except BackendError as e:
                st.error(f"Server error ({e.status_code}). Please try again.")
            except Exception:
                st.error("Cannot reach the server.")


# ── Styles ─────────────────────────────────────────────────────────────────────

def _inject_login_styles() -> None:
    st.markdown(
        """
        <style>
        /* Centre the login card */
        .login-card {
            text-align: center;
            padding: 60px 20px 30px;
        }
        .login-icon  { font-size: 3.5rem; margin-bottom: 10px; }
        .login-title { font-size: 2rem; font-weight: 700;
                       color: #ececec; margin: 0 0 6px; }
        .login-sub   { color: #888; font-size: 0.95rem; margin: 0; }

        /* Stretch form elements nicely */
        .stTextInput > div > div > input {
            background: #1c1c1c !important;
            color: #ececec !important;
            border: 1px solid #333 !important;
            border-radius: 10px !important;
            font-size: 1rem !important;
            padding: 10px 14px !important;
        }
        .stFormSubmitButton > button {
            border-radius: 10px !important;
            font-weight: 600 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
