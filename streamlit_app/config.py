"""
config.py
---------
Central configuration for Bahi-Khata AI.
All environment variables and constants are read here so the rest of
the codebase never imports `os` directly.
"""

import os

# ── Backend endpoints ──────────────────────────────────────────────────────────
BACKEND_URL      = os.getenv("BACKEND_URL",      "http://localhost:3000/webhook/whatsapp")
TRANSACTIONS_URL = os.getenv("TRANSACTIONS_URL", "http://localhost:3000/webhook/transactions")
AUTH_URL         = os.getenv("AUTH_URL",         "http://localhost:3000/auth")

# ── Transaction type metadata ──────────────────────────────────────────────────
#   Each entry:  type_key -> (emoji_icon, display_label, css_class)
TRANSACTION_TYPES: dict[str, tuple[str, str, str]] = {
    "borrowed": ("🔴", "Borrowed",  "borrowed"),
    "lent":     ("🟢", "Lent",      "lent"),
    "income":   ("💚", "Income",    "income"),
    "expense":  ("🟡", "Expense",   "expense"),
    "credit":   ("🔵", "Credit",    "credit"),
    "debit":    ("🔴", "Debit",     "debit"),
    "received": ("✅", "Received",  "received"),
    "returned": ("🟣", "Returned",  "returned"),
    "unknown":  ("⚪", "Unknown",   "unknown"),
}

# ── Example prompts shown on the welcome screen ────────────────────────────────
EXAMPLE_PROMPTS: list[str] = [
    "💸 Rahul ko 500 diye",
    "🔴 I borrowed ₹2000 from Mohan",
    "💚 Got salary of 40,000",
    "🏠 Paid 8000 rent to landlord",
    "🟢 Lent 1500 to Priya",
    "↩️ Ramesh wapas kiya 300",
    "📦 Sold goods worth 3000 to Amit",
    "💳 Invested 10000 in FD",
]
