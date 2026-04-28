"""
session.py
----------
All Streamlit session-state management lives here.
Keeping this separate from both UI and API logic makes the state
contract explicit and easy to reason about.
"""

import streamlit as st
import api_client
from config import TRANSACTION_TYPES


def init_session(phone_number: str) -> None:
    """
    Initialise (or reset) session state when the phone number changes.

    Fetches the user's transaction history from the backend and pre-fills
    the chat with a confirmation bubble for each past transaction.

    Parameters
    ----------
    phone_number : str
        The user's phone number (used as their unique ID).
    """
    if st.session_state.get("phone") == phone_number and "messages" in st.session_state:
        return  # Already initialised for this number

    st.session_state.phone    = phone_number
    st.session_state.messages = []
    st.session_state.history  = []

    history = api_client.fetch_transactions(phone_number)
    st.session_state.history = history

    for tx in reversed(history):
        st.session_state.messages.append(
            _make_assistant_message(tx)
        )


def add_user_message(text: str) -> None:
    st.session_state.messages.append({"role": "user", "content": text})


def add_assistant_transaction(tx: dict) -> None:
    """Record a new transaction in both the chat and the history sidebar."""
    st.session_state.messages.append(_make_assistant_message(tx))
    st.session_state.history.insert(0, tx)


def add_assistant_text(text: str) -> None:
    st.session_state.messages.append({"role": "assistant", "content": text})


# ── Private helpers ────────────────────────────────────────────────────────────

def format_transaction_message(tx: dict) -> str:
    """
    Build a human-readable markdown confirmation for a recorded transaction.

    Parameters
    ----------
    tx : dict
        The transaction document returned by the backend.

    Returns
    -------
    str
        A markdown-formatted confirmation message.
    """
    t     = tx.get("type", "unknown")
    amt   = tx.get("amount")
    party = tx.get("party")
    date  = tx.get("date", "")
    notes = tx.get("notes", "")

    icon, _, _ = TRANSACTION_TYPES.get(t, ("📌", t.title(), "unknown"))

    parts = [p for p in [
        f"**₹{amt:,.0f}**" if amt else "",
        f"with **{party}**" if party else "",
        f"on {date}" if date else "",
    ] if p]

    lines = [f"{icon} Transaction recorded: {' '.join(parts)}"]
    if notes:
        lines.append(f"📝 _{notes}_")

    return "\n".join(lines)


def _make_assistant_message(tx: dict) -> dict:
    return {
        "role":    "assistant",
        "content": format_transaction_message(tx),
        "tx_type": tx.get("type", "unknown"),
    }
