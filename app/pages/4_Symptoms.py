
import streamlit as st
import sqlite3
from pathlib import Path

st.set_page_config(
    page_title="Symptom Assessment",
    page_icon="🌷",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "users.db"

# LOGIN CHECK
if not st.session_state.get("logged_in", False):
    st.warning("Please login first.")
    st.stop()

email = st.session_state.get("user_email", "")

# DATABASE CONNECTION
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS symptoms (
    email TEXT PRIMARY KEY,
    cycle_phase TEXT,
    flow_intensity INTEGER,
    fatigue INTEGER,
    cramps INTEGER,
    headache INTEGER,
    bloating INTEGER,
    acne INTEGER,
    sugar_cravings INTEGER,
    symptom_score INTEGER
)
""")

conn.commit()

# LOAD EXISTING DATA
cursor.execute(
    "SELECT * FROM symptoms WHERE email = ?",
    (email,)
)

existing = cursor.fetchone()
conn.close()

# CUSTOM CSS
st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #fff7fb, #f7f4ff);
}

.block-container {
    max-width: 1100px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.symptom-banner {
    background: linear-gradient(120deg, #f8c8dc, #e6d5fa);
    padding: 28px;
    border-radius: 18px;
    margin-bottom: 25px;
}

.symptom-banner h1 {
    color: #50334f;
    font-size: 30px;
}

.symptom-banner p {
    color: #654d67;
    font-size: 16px;
}

.section-card {
    background: white;
    padding: 20px;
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

</style>
""", unsafe_allow_html=True)

# HEADER
user_name = st.session_state.get("user_name", "User")

st.markdown(f"""
<div class="symptom-banner">
    <h1>🌷 Menstrual Symptom Assessment</h1>
    <p>
        Hello {user_name}! Tell us how you feel during your current
        menstrual cycle to explore personalized nutrition suggestions.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("### 💗 Complete Your Symptom Assessment")

st.info(
    "Select a level from 1 to 5 for each symptom. "
    "1 = Very Low | 5 = Very High"
)

# DEFAULT VALUES
phases = ["menstrual", "follicular", "ovulatory", "luteal"]

phase_default = (
    existing[1]
    if existing and existing[1] in phases
    else "menstrual"
)

flow_default = int(existing[2]) if existing else 3
fatigue_default = int(existing[3]) if existing else 3
cramps_default = int(existing[4]) if existing else 3
headache_default = int(existing[5]) if existing else 2
bloating_default = int(existing[6]) if existing else 2
acne_default = int(existing[7]) if existing else 2
cravings_default = int(existing[8]) if existing else 3
score_default = int(existing[9]) if existing else 12

# ASSESSMENT FORM
with st.form("symptom_form"):

    # SECTION 1
    st.markdown("#### 🌸 1. Menstrual Cycle Information")

    col1, col2 = st.columns(2)

    with col1:
        phase = st.selectbox(
            "Current Menstrual Cycle Phase",
            phases,
            index=phases.index(phase_default),
            format_func=lambda x: x.capitalize()
        )

    with col2:
        flow = st.slider(
            "Menstrual Flow Intensity",
            min_value=1,
            max_value=5,
            value=flow_default
        )

    st.divider()

    # SECTION 2
    st.markdown("#### 🌿 2. Physical Symptoms")

    st.write("Rate how strongly you are experiencing each symptom.")

    col3, col4 = st.columns(2)

    with col3:
        fatigue = st.slider(
            "😴 Fatigue / Tiredness",
            1, 5,
            fatigue_default
        )

        cramps = st.slider(
            "🌷 Menstrual Cramps",
            1, 5,
            cramps_default
        )

        headache = st.slider(
            "🤕 Headache",
            1, 5,
            headache_default
        )

    with col4:
        bloating = st.slider(
            "🩷 Bloating",
            1, 5,
            bloating_default
        )

        acne = st.slider(
            "✨ Acne",
            1, 5,
            acne_default
        )

    st.divider()

    # SECTION 3
    st.markdown("#### 🍫 3. Food Cravings")

    sugar_cravings = st.slider(
        "Sugar Cravings",
        min_value=1,
        max_value=5,
        value=cravings_default,
        help="1 = Very Low, 5 = Very High"
    )

    st.divider()

    # SECTION 4
    st.markdown("#### 💗 4. Overall Symptom Level")

    symptom_score = st.slider(
        "How severe are your overall symptoms?",
        min_value=0,
        max_value=25,
        value=score_default
    )

    st.caption(
        "Select your overall self-reported symptom score from 0 to 25."
    )

    submitted = st.form_submit_button(
        "🌸 Submit Assessment & Get Recommendations",
        use_container_width=True
    )

# SAVE ASSESSMENT
if submitted:

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR REPLACE INTO symptoms
    (email, cycle_phase, flow_intensity, fatigue,
     cramps, headache, bloating, acne,
     sugar_cravings, symptom_score)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        email,
        phase,
        flow,
        fatigue,
        cramps,
        headache,
        bloating,
        acne,
        sugar_cravings,
        symptom_score
    ))

    conn.commit()
    conn.close()

    st.session_state["symptoms_completed"] = True

    st.success("Your symptom assessment has been saved successfully! 🌸")

    st.switch_page("pages/5_Recommendations.py")

# FOOTER
st.divider()

st.caption(
    "This assessment supports educational nutrition recommendations "
    "and is not a medical diagnosis."
)
