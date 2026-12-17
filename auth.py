import os

import streamlit as st
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()


def get_supabase_client():
    """Create a Supabase client using the publishable/anon key."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")

    if not url or not key:
        raise ValueError("SUPABASE_URL or SUPABASE_KEY is missing from .env.")

    # Never put the service_role key in a client-side application.
    return create_client(url, key)


def _save_session(session):
    if not session or not session.user:
        raise ValueError("Supabase did not return a valid user session.")

    st.session_state["access_token"] = session.access_token
    st.session_state["refresh_token"] = session.refresh_token
    st.session_state["user_id"] = str(session.user.id)
    st.session_state["email"] = session.user.email or ""


def _clear_session():
    for key in ("access_token", "refresh_token", "user_id", "email"):
        st.session_state.pop(key, None)


def get_authenticated_client():
    """Restore/refresh the current user's Supabase session for this Streamlit run."""
    access_token = st.session_state.get("access_token")
    refresh_token = st.session_state.get("refresh_token")

    if not access_token or not refresh_token:
        return None

    try:
        client = get_supabase_client()
        client.auth.set_session(access_token, refresh_token)

        session = client.auth.get_session()
        if not session or not session.user:
            _clear_session()
            return None

        # Save refreshed tokens if Supabase rotated them.
        _save_session(session)
        return client

    except Exception:
        # An expired/revoked session must not leave the app in an authenticated state.
        _clear_session()
        return None


def show_auth_page():
    st.title("🎓 AI Study Buddy")
    st.subheader("Your Personal AI Learning Assistant")

    choice = st.radio("Choose an option", ["Login", "Sign Up"], horizontal=True)
    email = st.text_input("Email", key="auth_email").strip()
    password = st.text_input("Password", type="password", key="auth_password")

    if choice == "Sign Up":
        st.caption("Use a password with at least 8 characters.")
        if st.button("Create Account", type="primary"):
            if not email or len(password) < 8:
                st.error("Enter a valid email and a password of at least 8 characters.")
                return

            try:
                client = get_supabase_client()
                response = client.auth.sign_up(
                    {"email": email, "password": password}
                )

                if response.session:
                    _save_session(response.session)
                    st.success("Account created successfully.")
                    st.rerun()
                else:
                    st.success(
                        "Account created. Check your email and confirm your address, "
                        "then return here to log in."
                    )
            except Exception:
                st.error("Sign-up failed. Check the email, password and Supabase Auth settings.")

    else:
        if st.button("Login", type="primary"):
            if not email or not password:
                st.error("Enter your email and password.")
                return

            try:
                client = get_supabase_client()
                response = client.auth.sign_in_with_password(
                    {"email": email, "password": password}
                )
                _save_session(response.session)
                st.success("Login successful.")
                st.rerun()
            except Exception:
                st.error("Login failed. Check your credentials and confirm your email address.")


def logout():
    try:
        client = get_authenticated_client()
        if client:
            client.auth.sign_out()
    except Exception:
        pass
    finally:
        _clear_session()
        st.rerun()
