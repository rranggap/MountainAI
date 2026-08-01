"""Shared helpers for calling the MountainAI backend."""

import requests
import streamlit as st

API = "http://127.0.0.1:8000"


def get(path: str, **kwargs) -> dict | list | None:
    """GET request with error handling."""
    try:
        r = requests.get(f"{API}{path}", timeout=30, **kwargs)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error("Backend tidak terhubung. Pastikan server berjalan di port 8000.")
    except requests.exceptions.HTTPError as e:
        st.error(f"Error {e.response.status_code}: {e.response.text[:200]}")
    except Exception as e:
        st.error(f"Request gagal: {e}")
    return None


def post_json(path: str, data: dict, **kwargs) -> dict | None:
    """POST JSON with error handling."""
    try:
        r = requests.post(f"{API}{path}", json=data, timeout=60, **kwargs)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error("Backend tidak terhubung. Pastikan server berjalan di port 8000.")
    except requests.exceptions.HTTPError as e:
        st.error(f"Error {e.response.status_code}: {e.response.text[:200]}")
    except Exception as e:
        st.error(f"Request gagal: {e}")
    return None


def post_file(path: str, file, timeout: int = 1200, **kwargs) -> dict | None:
    """POST file upload with error handling."""
    try:
        files = {"file": (file.name, file.getvalue(), file.type)}
        r = requests.post(f"{API}{path}", files=files, timeout=timeout, **kwargs)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error("Backend tidak terhubung. Pastikan server berjalan di port 8000.")
    except requests.exceptions.HTTPError as e:
        st.error(f"Error {e.response.status_code}: {e.response.text[:200]}")
    except Exception as e:
        st.error(f"Request gagal: {e}")
    return None