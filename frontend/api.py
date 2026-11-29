import os
import requests
import streamlit as st

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


def login(email: str, password: str):
    """Authenticate a user and return the access token."""

    try:
        response = requests.post(
            f"{API_URL}/auth/login",
            data={
                "username": email,
                "password": password,
            },
            timeout=10,
        )

        if response.status_code == 200:
            return response.json()

        return None

    except requests.RequestException:
        return None


def api_request(method: str, endpoint: str, **kwargs):
    """Send an authenticated request to FastAPI."""

    token = st.session_state.get("access_token")

    headers = kwargs.pop("headers", {})
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method,
            f"{API_URL}{endpoint}",
            headers=headers,
            timeout=15,
            **kwargs,
        )

        if response.status_code == 401:
            st.session_state.access_token = None
            st.session_state.logged_in = False
            st.error("Session expired. Please log in again.")
            st.rerun()

        response.raise_for_status()

        if response.status_code == 204:
            return None

        return response.json()

    except requests.RequestException as error:
        st.error(f"API request failed: {error}")
        return None
