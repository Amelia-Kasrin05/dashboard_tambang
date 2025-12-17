import streamlit as st
import hashlib

USERS = {
    "admin": {
        "password": "admin123",
        "name": "Administrator",
        "role": "Admin"
    },
    "supervisor": {
        "password": "super123",
        "name": "Supervisor",
        "role": "Supervisor"
    },
    "operator1": {
        "password": "oper123",
        "name": "Operator 1",
        "role": "Operator"
    },
    "operator2": {
        "password": "oper123",
        "name": "Operator 2",
        "role": "Operator"
    },
    "viewer": {
        "password": "view123",
        "name": "Viewer",
        "role": "Viewer"
    }
}

def _hash(pwd: str) -> str:
    return hashlib.sha256(pwd.encode()).hexdigest()

HASHED_USERS = {
    u: {**v, "password": _hash(v["password"])}
    for u, v in USERS.items()
}

def check_authentication() -> bool:
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if st.session_state.authenticated:
        return True

    st.title("🔐 Login Dashboard Tambang")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = HASHED_USERS.get(username)
        if user and _hash(password) == user["password"]:
            st.session_state.authenticated = True
            st.session_state.user = user
            st.session_state.username = username
            st.rerun()
        else:
            st.error("Username atau password salah")

    return False

def show_user_info_sidebar():
    user = st.session_state.get("user")
    if not user:
        return

    st.markdown("---")
    st.markdown(f"**👤 {user['name']}**")
    st.caption(f"Role: {user['role']}")

    if st.button("Logout"):
        st.session_state.clear()
        st.rerun()
