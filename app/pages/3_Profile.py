
import streamlit as st
import sqlite3
from pathlib import Path

st.set_page_config(
    page_title="Personal Health Profile",
    page_icon="👤",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "users.db"

# LOGIN CHECK
if not st.session_state.get("logged_in", False):
    st.warning("Please login first.")
    st.stop()

email = st.session_state.get("user_email", "")

# DATABASE
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS profiles (
    email TEXT PRIMARY KEY,
    age INTEGER,
    height REAL,
    weight REAL,
    bmi REAL,
    sleep_hours REAL,
    water_intake REAL,
    activity_level TEXT
)
""")

cursor.execute("PRAGMA table_info(profiles)")
columns = [column[1] for column in cursor.fetchall()]

if "stress_level" not in columns:
    cursor.execute("""
    ALTER TABLE profiles
    ADD COLUMN stress_level INTEGER DEFAULT 3
    """)

conn.commit()

cursor.execute(
    "SELECT * FROM profiles WHERE email = ?",
    (email,)
)

existing = cursor.fetchone()
conn.close()

# CSS DESIGN
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #fff7fb, #f7f4ff);
}

.block-container {
    max-width: 1050px;
    padding-top: 2rem;
}

.profile-banner {
    background: linear-gradient(120deg, #f8c8dc, #e6d5fa);
    padding: 28px;
    border-radius: 18px;
    margin-bottom: 25px;
}

.profile-banner h1 {
    color: #50334f;
    font-size: 30px;
}

.profile-banner p {
    color: #654d67;
    font-size: 16px;
}

.section-card {
    background: white;
    padding: 18px;
    border-radius: 15px;
    border: 1px solid #f0dfeb;
    margin-bottom: 15px;
}

.stButton > button,
.stFormSubmitButton > button {
    background: #e9c9e5;
    color: #50334f;
    border: 1px solid #d9b9d5;
    border-radius: 10px;
    font-weight: 600;
    min-height: 45px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #f5dced;
    color: #50334f;
    border-color: #c58cbb;
}

div[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #f0dfeb;
    border-radius: 12px;
    padding: 15px;
}
</style>
""", unsafe_allow_html=True)

# HEADER
user_name = st.session_state.get("user_name", "User")

st.markdown(f"""
<div class="profile-banner">
    <h1>👤 Personal Health Profile</h1>
    <p>Welcome, {user_name}! Share your basic health and lifestyle details.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("### 🌸 Complete Your Health Profile")
st.write("Your details help the system explore personalized nutrition suggestions.")

# DEFAULT VALUES
age_default = int(existing[1]) if existing and existing[1] is not None else 22
height_default = float(existing[2]) if existing and existing[2] is not None else 160.0
weight_default = float(existing[3]) if existing and existing[3] is not None else 55.0
sleep_default = float(existing[5]) if existing and existing[5] is not None else 7.0
water_default = float(existing[6]) if existing and existing[6] is not None else 2.0

activity_options = ["low", "moderate", "high"]

default_activity = (
    existing[7]
    if existing and existing[7] in activity_options
    else "moderate"
)

stress_default = (
    int(existing[8])
    if existing and existing[8] is not None
    else 3
)

# PROFILE FORM
with st.form("profile_form"):

    st.markdown("#### 👤 Personal Information")

    age = st.number_input(
        "Age (years)",
        min_value=18,
        max_value=45,
        value=age_default
    )

    st.divider()

    st.markdown("#### ⚖️ Body Measurements")

    col1, col2 = st.columns(2)

    with col1:
        height = st.number_input(
            "Height (cm)",
            min_value=120.0,
            max_value=200.0,
            value=height_default,
            step=0.5
        )

    with col2:
        weight = st.number_input(
            "Weight (kg)",
            min_value=30.0,
            max_value=150.0,
            value=weight_default,
            step=0.5
        )

    bmi = weight / ((height / 100) ** 2)

    st.metric("📊 Calculated BMI", f"{bmi:.2f}")

    st.caption(
        "BMI is a screening measure and should not be treated as a diagnosis."
    )

    st.divider()

    st.markdown("#### 🌿 Lifestyle Information")

    col3, col4 = st.columns(2)

    with col3:
        sleep_hours = st.slider(
            "Average Sleep Hours",
            min_value=4.0,
            max_value=12.0,
            value=sleep_default,
            step=0.5
        )

    with col4:
        water_intake = st.slider(
            "Daily Water Intake (Litres)",
            min_value=0.5,
            max_value=5.0,
            value=water_default,
            step=0.5
        )

    activity_level = st.selectbox(
        "Activity Level",
        activity_options,
        index=activity_options.index(default_activity),
        format_func=lambda x: x.capitalize()
    )

    st.divider()

    st.markdown("#### 🧘 Mental Wellness")

    stress_level = st.slider(
        "Current Stress Level",
        min_value=1,
        max_value=5,
        value=stress_default,
        help="1 = Very Low Stress, 5 = Very High Stress"
    )

    stress_labels = {
        1: "Very Low",
        2: "Low",
        3: "Moderate",
        4: "High",
        5: "Very High"
    }

    st.info(
        f"Your selected stress level: {stress_labels[stress_level]}"
    )

    submitted = st.form_submit_button(
        "💗 Save Profile",
        use_container_width=True
    )

# SAVE PROFILE
if submitted:

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR REPLACE INTO profiles
    (email, age, height, weight, bmi,
     sleep_hours, water_intake, activity_level, stress_level)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        email,
        age,
        height,
        weight,
        bmi,
        sleep_hours,
        water_intake,
        activity_level,
        stress_level
    ))

    conn.commit()
    conn.close()

    st.session_state["profile_completed"] = True

    st.success("🌸 Your profile has been saved successfully!")

    st.info("Next step: Open Symptoms from the sidebar to continue your assessment.")

st.divider()

st.caption(
    "Personalized Nutrition Recommendation using Machine Learning and GAN"
)
