
import streamlit as st
import sqlite3
import hashlib
from pathlib import Path

# DATABASE PATH
BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "users.db"

# PAGE TITLE
st.title("🔐 Login")
st.write("Welcome back! Login to access your account.")

# ALREADY LOGGED IN CHECK
if st.session_state.get("logged_in", False):
    st.success("You are already logged in.")
    st.rerun()

# LOGIN FORM
with st.form("login_form"):

    st.subheader("Login to Your Account")

    email = st.text_input(
        "Email Address",
        placeholder="Enter your registered email"
    )

    password = st.text_input(
        "Password",
        type="password",
        placeholder="Enter your password"
    )

    login_button = st.form_submit_button(
        "Login",
        use_container_width=True
    )

# LOGIN VALIDATION
if login_button:

    email = email.strip().lower()

    if not email or not password:
        st.warning("Please enter both email and password.")

    else:
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            cursor.execute(
                "SELECT name, password FROM users WHERE email = ?",
                (email,)
            )

            user = cursor.fetchone()

            conn.close()

            if user is None:
                st.error("Account not found. Please register first.")

            else:
                stored_name = user[0]
                stored_password = user[1]

                entered_password = hashlib.sha256(
                    password.encode()
                ).hexdigest()

                if entered_password == stored_password:

                    # SAVE USER SESSION
                    st.session_state["logged_in"] = True
                    st.session_state["user_name"] = stored_name
                    st.session_state["user_email"] = email

                    st.success("Login successful! Welcome, " + stored_name)

                    # RELOAD APP NAVIGATION
                    st.rerun()

                else:
                    st.error("Incorrect password. Please try again.")

        except sqlite3.Error as e:
            st.error(f"Database error: {e}")

# REGISTRATION LINK
st.divider()

st.write("Don't have an account?")
st.info("Please use the Register page from the sidebar to create an account.")
