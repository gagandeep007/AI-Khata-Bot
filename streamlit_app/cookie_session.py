"""
cookie_session.py
-----------------
Browser-cookie–based session persistence for Bahi-Khata AI.

Uses `streamlit-cookies-controller` to read and write a signed session
token in the browser. The token itself is validated server-side so the
browser cannot forge or tamper with the session.

Public API
----------
restore_session_from_cookie() -> bool
    Call once at the very top of app.py (after inject_styles).
    Returns True if a valid session was found and st.session_state
    was populated.  Returns False if no cookie or cookie is invalid.

save_session_to_cookie(phone_number, token)
    Call immediately after a successful TOTP login.

clear_session_cookie()
    Call on sign-out.
"""

import streamlit as st
from streamlit_cookies_controller import CookieController
import api_client
import time

# Cookie name stored in the browser.
_COOKIE_NAME = "bk_session"

def _get_controller() -> CookieController:
    """
    Get the cookie controller. We store it in session_state to avoid 
    the CachedWidgetWarning while still maintaining a single instance.
    """
    if "cookie_controller" not in st.session_state:
        st.session_state.cookie_controller = CookieController()
    return st.session_state.cookie_controller


def restore_session_from_cookie() -> bool:
    """
    Attempt to restore authentication from a browser cookie.
    """
    # If already authenticated in this session, no need to check cookies
    if st.session_state.get("authenticated"):
        return True

    controller = _get_controller()
    
    # Try to get the token. 
    # Note: On the very first run after a refresh, controller.get() might return None
    # even if a cookie exists because the frontend component hasn't reported back yet.
    token = controller.get(_COOKIE_NAME)

    if not token:
        # If we expect a cookie but don't see it yet, we might need to wait a beat
        # but in Streamlit we usually just wait for the next rerun or trigger one.
        return False

    try:
        result = api_client.validate_session(token)
        if result.get("valid") and result.get("phoneNumber"):
            st.session_state.authenticated = True
            st.session_state.phone         = result["phoneNumber"]
            st.session_state.session_token = token
            
            # Since we just restored auth, we should trigger a rerun to make sure
            # all other components (like history) load correctly.
            st.rerun()
            return True
    except Exception as e:
        # Network errors should not crash the app, but we log them
        # st.error(f"Debug: Session validation failed: {str(e)}")
        pass

    # Token is invalid — clear the stale cookie
    _clear_cookie(controller)
    return False


def save_session_to_cookie(phone_number: str, token: str) -> None:
    """
    Persist the session token in the browser as a cookie.
    """
    controller = _get_controller()
    
    # Set the cookie. streamlit-cookies-controller handles the browser-side set.
    controller.set(_COOKIE_NAME, token)
    
    # Also update session state immediately
    st.session_state.session_token = token
    st.session_state.phone         = phone_number
    st.session_state.authenticated = True


def clear_session_cookie() -> None:
    """
    Remove the session cookie and call the backend to invalidate the token.
    """
    token = st.session_state.get("session_token")

    if token:
        api_client.delete_session(token)

    controller = _get_controller()
    _clear_cookie(controller)

    # Clear all auth + chat state
    keys_to_clear = [
        "authenticated", "phone", "session_token",
        "messages", "history",
        "auth_step", "auth_phone", "qr_data_url", "is_new_user",
    ]
    for key in keys_to_clear:
        st.session_state.pop(key, None)


def _clear_cookie(controller: CookieController) -> None:
    """Remove the cookie from the browser."""
    try:
        controller.remove(_COOKIE_NAME)
    except:
        pass
