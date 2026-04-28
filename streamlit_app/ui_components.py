"""
ui_components.py
----------------
Reusable Streamlit UI building blocks for Bahi-Khata AI.

Each function renders a discrete piece of the interface and has no
side-effects outside of what it draws to the Streamlit canvas.
Design: ChatGPT-style dark theme with high-contrast text.
"""

import streamlit as st
from config import TRANSACTION_TYPES, EXAMPLE_PROMPTS
import cookie_session


# ── CSS ────────────────────────────────────────────────────────────────────────

def inject_styles() -> None:
    """
    Inject the application-wide custom CSS.

    Uses Streamlit's config.toml for base theming (backgroundColor, textColor,
    primaryColor, font) and this function only for component-specific overrides
    that the config file cannot control.
    """
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif !important;
        }

        /* ── Sidebar ── */
        section[data-testid="stSidebar"] {
            background-color: #111111 !important;
            border-right: 1px solid #222 !important;
        }
        /* Ensure all sidebar text is bright enough */
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] div {
            color: #d4d4d4 !important;
        }
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: #ffffff !important;
        }

        /* ── Main content area ── */
        .main .block-container {
            padding-top: 1rem;
            max-width: 860px;
        }

        /* ── Page header ── */
        .bk-header {
            display: flex;
            align-items: center;
            gap: 14px;
            padding: 10px 0 14px;
            border-bottom: 1px solid #222;
            margin-bottom: 20px;
        }
        .bk-header .logo  { font-size: 2.2rem; line-height: 1; }
        .bk-header .title {
            font-size: 1.45rem;
            font-weight: 700;
            color: #ffffff;
            letter-spacing: -0.4px;
            line-height: 1.2;
        }
        .bk-header .sub {
            font-size: 0.78rem;
            color: #888;
            margin-top: 2px;
        }

        /* ── Chat messages ── */
        [data-testid="stChatMessageContent"] p,
        [data-testid="stChatMessageContent"] li,
        [data-testid="stChatMessageContent"] span {
            font-size: 0.96rem !important;
            line-height: 1.7 !important;
            color: #e8e8e8 !important;
        }
        /* User message background */
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
            background: #1a1a2e;
            border-radius: 12px;
            padding: 4px 8px;
        }

        /* ── Chat input ── */
        [data-testid="stChatInput"] textarea {
            background-color: #1c1c1c !important;
            color: #ececec !important;
            border: 1px solid #333 !important;
            border-radius: 12px !important;
            font-size: 0.95rem !important;
        }
        [data-testid="stChatInput"] textarea::placeholder {
            color: #666 !important;
        }

        /* ── Text inputs (phone, OTP etc.) ── */
        .stTextInput > div > div > input {
            background: #1c1c1c !important;
            color: #ececec !important;
            border: 1px solid #333 !important;
            border-radius: 10px !important;
            font-size: 0.95rem !important;
        }
        .stTextInput label {
            color: #cccccc !important;
            font-weight: 500 !important;
        }

        /* ── Buttons ── */
        .stButton > button,
        .stFormSubmitButton > button {
            background: #7c3aed !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            transition: opacity 0.2s ease;
        }
        .stButton > button:hover,
        .stFormSubmitButton > button:hover {
            opacity: 0.85 !important;
        }

        /* ── Expander (sidebar transaction history) ── */
        .streamlit-expanderHeader {
            background: #1a1a1a !important;
            color: #d0d0d0 !important;
            border-radius: 8px !important;
        }
        .streamlit-expanderContent {
            background: #141414 !important;
            color: #cccccc !important;
        }

        /* ── Transaction type pills ── */
        .tx-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            margin-top: 6px;
            letter-spacing: 0.2px;
        }
        /* High-contrast backgrounds so text is always legible */
        .tx-pill.borrowed { background:#3b0000; color:#ff9f9f; border:1px solid #7f1d1d; }
        .tx-pill.lent     { background:#003b1a; color:#6ee7b7; border:1px solid #065f46; }
        .tx-pill.income   { background:#003b10; color:#86efac; border:1px solid #166534; }
        .tx-pill.expense  { background:#3b2800; color:#fcd34d; border:1px solid #92400e; }
        .tx-pill.credit   { background:#001b3b; color:#93c5fd; border:1px solid #1e40af; }
        .tx-pill.debit    { background:#3b0000; color:#fca5a5; border:1px solid #991b1b; }
        .tx-pill.received { background:#003b1a; color:#6ee7b7; border:1px solid #065f46; }
        .tx-pill.returned { background:#1e003b; color:#d8b4fe; border:1px solid #6b21a8; }
        .tx-pill.unknown  { background:#1e1e1e; color:#a0a0a0; border:1px solid #3a3a3a; }

        /* ── Welcome / example chips ── */
        .welcome-wrap {
            text-align: center;
            padding: 50px 20px 20px;
        }
        .welcome-wrap h2 {
            color: #f0f0f0;
            font-size: 1.5rem;
            font-weight: 700;
            margin-bottom: 6px;
        }
        .welcome-wrap p { color: #777; font-size: 0.9rem; }

        .ex-chip {
            display: inline-block;
            background: #1c1c1c;
            border: 1px solid #2e2e2e;
            border-radius: 8px;
            padding: 7px 14px;
            margin: 5px 4px;
            font-size: 0.84rem;
            color: #c0c0c0;
            cursor: default;
            transition: border-color 0.15s ease;
        }
        .ex-chip:hover { border-color: #7c3aed; }

        /* ── Spinner text ── */
        .stSpinner > div > div {
            color: #ececec !important;
        }

        /* ── Caption / helper text ── */
        .stCaption, [data-testid="stCaptionContainer"] p {
            color: #888 !important;
            font-size: 0.78rem !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ── Page sections ──────────────────────────────────────────────────────────────

def render_header() -> None:
    """Render the top page header bar."""
    st.markdown(
        """
        <div class="bk-header">
          <span class="logo">📓</span>
          <div>
            <div class="title">Bahi-Khata AI</div>
            <div class="sub">Record transactions · Ask questions · Hindi · Punjabi · English</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_example_prompts() -> None:
    """Show example prompt chips on an empty chat screen."""
    chips = "".join(f'<span class="ex-chip">{p}</span>' for p in EXAMPLE_PROMPTS)
    st.markdown(
        f"""
        <div class="welcome-wrap">
            <h2>What would you like to record today?</h2>
            <p>Try one of these, or type your own in Hindi, Punjabi, or English.</p>
            <div style="margin-top:18px;">{chips}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_transaction_pill(tx_type: str) -> None:
    """Render a coloured transaction-type pill badge."""
    icon, label, css = TRANSACTION_TYPES.get(
        tx_type, ("⚪", tx_type.title(), "unknown")
    )
    st.markdown(
        f'<span class="tx-pill {css}">{icon} {label}</span>',
        unsafe_allow_html=True,
    )


# ── Sidebar ────────────────────────────────────────────────────────────────────

def render_sidebar(history: list[dict], phone_number: str = "") -> None:
    """
    Render the sidebar with user info, recent transactions, and sign-out.

    Parameters
    ----------
    history : list[dict]
        Recent transaction list for the current user.
    phone_number : str
        The authenticated user's phone number (shown in sidebar header).
    """
    with st.sidebar:
        st.markdown("## 📓 Bahi-Khata AI")

        if phone_number:
            st.markdown(
                f"<p style='color:#888; font-size:0.8rem; margin-top:-8px;'>"
                f"Signed in as <strong style='color:#c0c0c0'>{phone_number}</strong></p>",
                unsafe_allow_html=True,
            )

        st.markdown("---")
        st.markdown("### 📋 Recent Transactions")

        if history:
            for tx in history[:10]:
                t = tx.get("type", "unknown")
                icon, label, _ = TRANSACTION_TYPES.get(t, ("⚪", t.title(), "unknown"))
                with st.expander(f"{icon} {tx.get('date', '—')} · {label}"):
                    if tx.get("amount"):
                        st.markdown(f"**Amount:** ₹{tx['amount']:,.0f}")
                    if tx.get("party"):
                        st.markdown(f"**Party:** {tx['party']}")
                    if tx.get("notes"):
                        st.markdown(f"**Notes:** {tx['notes']}")
        else:
            st.caption("No transactions recorded yet.")

        st.markdown("---")

        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        if st.button("🚪 Sign Out", use_container_width=True):
            cookie_session.clear_session_cookie()
            st.rerun()



# ── Chat helpers ───────────────────────────────────────────────────────────────


def render_chat_history(messages: list[dict]) -> None:
    """Render all stored chat messages in sequence."""
    for msg in messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("tx_type"):
                render_transaction_pill(msg["tx_type"])


def render_user_message(text: str, uploaded_files: list) -> None:
    """
    Render a user chat bubble with optional file previews.

    Parameters
    ----------
    text : str
        The text portion of the user's message.
    uploaded_files : list
        Streamlit UploadedFile objects attached to the message.
    """
    with st.chat_message("user"):
        st.markdown(text)
        for uf in uploaded_files:
            if uf.type.startswith("image/"):
                st.image(uf, width=200)
            else:
                st.caption(f"📎 {uf.name}")
