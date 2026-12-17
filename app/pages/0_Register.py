
import streamlit as st
import sqlite3
import hashlib
import re
from pathlib import Path

st.set_page_config(
    page_title="Create Account",
    page_icon="🌸",
    layout="centered"
)

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "users.db"

# Create users table
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

conn.commit()
conn.close()

st.title("🌸 Create Your Account")
st.write("Welcome to Personalized Menstrual Nutrition System")
st.divider()

with st.form("registration_form"):

    name = st.text_input("Full Name")
    email = st.text_input("Email Address")
    password = st.text_input("Create Password", type="password")
    confirm_password = st.text_input(
        "Confirm Password",
        type="password"
    )

    submitted = st.form_submit_button(
        "Create Account",
        use_container_width=True
    )

    if submitted:

        if not name.strip() or not email.strip() or not password or not confirm_password:
            st.error("Please fill all the fields.")

        elif not re.match(
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
            email.strip()
        ):
            st.error("Please enter a valid email address.")

        elif len(password) < 8:
            st.error("Password must contain at least 8 characters.")

        elif password != confirm_password:
            st.error("Passwords do not match.")

        else:
            hashed_password = hashlib.sha256(
                password.encode()
            ).hexdigest()

            try:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO users (name, email, password)
                    VALUES (?, ?, ?)
                """, (
                    name.strip(),
                    email.strip().lower(),
                    hashed_password
                ))

                conn.commit()
                conn.close()

                st.success("Account created successfully! 🌸")
                st.info("Please login using your registered email and password.")

                # Go to Login page
                st.switch_page("pages/1_Login.py")

            except sqlite3.IntegrityError:
                st.error(
                    "This email is already registered. "
                    "Please login instead."
                )

            except Exception as e:
                st.error("Registration failed.")
                st.code(str(e))

st.divider()

if st.button("Already have an account? Login"):
    st.switch_page("pages/1_Login.py")

st.caption("Personalized Menstrual Nutrition System")
