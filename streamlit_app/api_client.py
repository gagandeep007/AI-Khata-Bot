"""
api_client.py
-------------
All HTTP communication with the NestJS backend is isolated here.
The rest of the application never calls `requests` directly.
"""

import requests
from typing import Optional
from config import BACKEND_URL, TRANSACTIONS_URL, AUTH_URL


class BackendError(Exception):
    """Raised when the backend returns an unexpected status code."""

    def __init__(self, status_code: int, body: str):
        self.status_code = status_code
        self.body = body
        super().__init__(f"Backend returned {status_code}: {body}")


def fetch_transactions(phone_number: str) -> list[dict]:
    """
    Retrieve the full transaction history for a given phone number.

    Returns an empty list if the request fails gracefully (e.g. no internet).
    Raises BackendError for non-200 responses.
    """
    try:
        res = requests.get(f"{TRANSACTIONS_URL}/{phone_number}", timeout=10)
        if res.status_code == 200:
            return res.json()
        raise BackendError(res.status_code, res.text)
    except requests.exceptions.ConnectionError:
        return []


def send_message(
    phone_number: str,
    message: str,
    image_file: Optional[tuple] = None,
    audio_file: Optional[tuple] = None,
) -> dict:
    """
    Send a user message (with optional image/audio attachments) to the backend.

    Parameters
    ----------
    phone_number : str
        The user's phone number used as their unique identifier.
    message : str
        The text message to send.
    image_file : tuple | None
        A (filename, bytes, mimetype) tuple for an attached image.
    audio_file : tuple | None
        A (filename, bytes, mimetype) tuple for an attached audio clip.

    Returns
    -------
    dict
        Parsed JSON response from the backend.

    Raises
    ------
    BackendError
        If the backend returns a non-2xx status code.
    requests.exceptions.ConnectionError
        If the backend cannot be reached.
    """
    payload = {"message": message, "phoneNumber": phone_number}
    files_payload: list[tuple] = []

    if image_file:
        name, data, mime = image_file
        files_payload.append(("file", (name, data, mime)))

    if audio_file:
        name, data, mime = audio_file
        files_payload.append(("audio", (name, data, mime)))

    if files_payload:
        response = requests.post(BACKEND_URL, data=payload, files=files_payload, timeout=30)
    else:
        response = requests.post(BACKEND_URL, data=payload, timeout=30)

    if response.status_code not in (200, 201):
        raise BackendError(response.status_code, response.text)

    return response.json()


def setup_auth(phone_number: str) -> dict:
    """
    Initialise TOTP for a phone number.

    Returns a dict with keys: secret, otpauthUrl, qrCodeDataUrl, isNewUser.
    """
    response = requests.post(
        f"{AUTH_URL}/setup",
        json={"phoneNumber": phone_number},
        timeout=10,
    )
    if response.status_code not in (200, 201):
        raise BackendError(response.status_code, response.text)
    return response.json()


def verify_auth(phone_number: str, token: str) -> dict:
    """
    Verify a 6-digit TOTP token for the given phone number.

    Returns a dict with keys: success (bool), message (str).
    """
    response = requests.post(
        f"{AUTH_URL}/verify",
        json={"phoneNumber": phone_number, "token": token},
        timeout=10,
    )
    if response.status_code not in (200, 201):
        raise BackendError(response.status_code, response.text)
    return response.json()


def create_session(phone_number: str) -> dict:
    """
    Mint a 30-day server-side session token after successful TOTP verification.

    Returns a dict with keys: token (str), expiresAt (str ISO date).
    """
    response = requests.post(
        f"{AUTH_URL}/session/create",
        json={"phoneNumber": phone_number},
        timeout=10,
    )
    if response.status_code not in (200, 201):
        raise BackendError(response.status_code, response.text)
    return response.json()


def validate_session(token: str) -> dict:
    """
    Validate a stored session token on page load.

    Returns a dict with keys: valid (bool), phoneNumber (str | None).
    """
    response = requests.post(
        f"{AUTH_URL}/session/validate",
        json={"token": token},
        timeout=10,
    )
    if response.status_code not in (200, 201):
        raise BackendError(response.status_code, response.text)
    return response.json()


def delete_session(token: str) -> None:
    """
    Invalidate a session token on sign-out.
    Failures are swallowed — the local state is always cleared regardless.
    """
    try:
        requests.post(
            f"{AUTH_URL}/session/delete",
            json={"token": token},
            timeout=10,
        )
    except Exception:  # noqa: BLE001
        pass
