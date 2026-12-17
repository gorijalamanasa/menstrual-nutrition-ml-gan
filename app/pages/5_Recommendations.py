
import streamlit as st
import sqlite3
import pandas as pd
import joblib
from pathlib import Path
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)

# PROJECT PATHS
BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "users.db"
MODEL_DIR = BASE_DIR / "models"
DATA_PATH = BASE_DIR / "data" / "food_database.csv"

# LOGIN CHECK
if not st.session_state.get("logged_in", False):
    st.warning("Please login first.")
    st.stop()

email = st.session_state.get("user_email", "")
user_name = st.session_state.get("user_name", "User")

# CUSTOM CSS
st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #fff7fb, #f7f4ff);
}

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.main-banner {
    background: linear-gradient(120deg, #f8c8dc, #e6d5fa);
    padding: 30px;
    border-radius: 20px;
    margin-bottom: 25px;
}

.main-banner h1 {
    color: #50334f;
    font-size: 30px;
}

.main-banner p {
    color: #654d67;
    font-size: 16px;
}

.section-box {
    background: white;
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #f0dfeb;
    margin-bottom: 18px;
}

.food-card {
    background: white;
    border: 1px solid #f0dfeb;
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 12px;
}

.stButton > button,
.stDownloadButton > button {
    background: #e9c9e5;
    color: #50334f;
    border: 1px solid #d9b9d5;
    border-radius: 10px;
    font-weight: 600;
    min-height: 43px;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #f5dced;
    color: #50334f;
    border-color: #c58cbb;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #f0dfeb;
    padding: 15px;
    border-radius: 13px;
}

</style>
""", unsafe_allow_html=True)

# HEADER
st.markdown(f"""
<div class="main-banner">
    <h1>🍎 Your Personalized Nutrition Plan</h1>
    <p>
        Welcome, {escape(str(user_name))}! Your nutrition suggestions
        are generated using your personal profile and menstrual symptoms.
    </p>
</div>
""", unsafe_allow_html=True)

# DATABASE TABLES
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

# Ensure stress_level column exists
cursor.execute("PRAGMA table_info(profiles)")
profile_columns = [column[1] for column in cursor.fetchall()]

if "stress_level" not in profile_columns:
    cursor.execute("""
    ALTER TABLE profiles
    ADD COLUMN stress_level INTEGER DEFAULT 3
    """)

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

profile = pd.read_sql_query(
    "SELECT * FROM profiles WHERE email = ?",
    conn,
    params=(email,)
)

symptoms = pd.read_sql_query(
    "SELECT * FROM symptoms WHERE email = ?",
    conn,
    params=(email,)
)

conn.close()

# CHECK PROFILE
if profile.empty:
    st.warning("Please complete your Personal Profile first.")
    if st.button("Go to Profile"):
        st.switch_page("pages/3_Profile.py")
    st.stop()

# CHECK SYMPTOMS
if symptoms.empty:
    st.warning("Please complete your Symptom Assessment first.")
    if st.button("Go to Symptoms"):
        st.switch_page("pages/4_Symptoms.py")
    st.stop()

p = profile.iloc[0]
s = symptoms.iloc[0]

# STRESS LEVEL
stress_level = (
    int(p["stress_level"])
    if pd.notna(p["stress_level"])
    else 3
)

stress_labels = {
    1: "Very Low",
    2: "Low",
    3: "Moderate",
    4: "High",
    5: "Very High"
}

# HEALTH PROFILE
st.markdown("## 💗 Your Health Profile")
st.caption("Your saved personal health information.")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Age", int(p["age"]))
col2.metric("BMI", f'{p["bmi"]:.2f}')
col3.metric("Sleep", f'{p["sleep_hours"]} hours')
col4.metric(
    "Stress Level",
    f"{stress_level}/5",
    stress_labels.get(stress_level, "Moderate")
)

st.markdown("## 🌷 Your Symptom Summary")

col1, col2, col3 = st.columns(3)

col1.metric("Cycle Phase", str(s["cycle_phase"]).title())
col2.metric("Flow Intensity", int(s["flow_intensity"]))
col3.metric("Symptom Score", int(s["symptom_score"]))

with st.expander("View all recorded symptoms"):
    symptom_col1, symptom_col2 = st.columns(2)

    with symptom_col1:
        st.write(f"**Fatigue:** {int(s['fatigue'])}/5")
        st.write(f"**Cramps:** {int(s['cramps'])}/5")
        st.write(f"**Headache:** {int(s['headache'])}/5")

    with symptom_col2:
        st.write(f"**Bloating:** {int(s['bloating'])}/5")
        st.write(f"**Acne:** {int(s['acne'])}/5")
        st.write(f"**Sugar Cravings:** {int(s['sugar_cravings'])}/5")

st.divider()

# MODEL INPUT
input_data = pd.DataFrame([{
    "age": p["age"],
    "bmi": p["bmi"],
    "sleep_hours": p["sleep_hours"],
    "stress_level": stress_level,
    "water_intake": p["water_intake"],
    "cycle_phase": s["cycle_phase"],
    "activity_level": p["activity_level"],
    "flow_intensity": s["flow_intensity"],
    "fatigue": s["fatigue"],
    "cramps": s["cramps"],
    "headache": s["headache"],
    "bloating": s["bloating"],
    "acne": s["acne"],
    "sugar_cravings": s["sugar_cravings"],
    "symptom_score": s["symptom_score"]
}])

# MACHINE LEARNING
st.markdown("## 🤖 Machine Learning Analysis")
st.write(
    "The trained models analyze your profile and symptoms "
    "to produce exploratory nutrition category scores."
)

try:
    preprocessor = joblib.load(
        MODEL_DIR / "preprocessor.pkl"
    )

    transformed_data = preprocessor.transform(input_data)

except Exception as e:
    st.error("Unable to process your profile.")
    st.code(str(e))
    st.stop()

model_categories = {
    "iron": "Iron Support",
    "magnesium": "Magnesium Support",
    "hydration": "Hydration Support",
    "anti_inflammatory": "Anti-inflammatory Foods",
    "reduced_sugar": "Reduced Sugar Choices",
    "hormone_support": "Hormone Support"
}

results = {}

for model_name, display_name in model_categories.items():

    model_path = MODEL_DIR / f"{model_name}_model.pkl"

    try:
        model = joblib.load(model_path)

        probabilities = model.predict_proba(
            transformed_data
        )[0]

        classes = list(model.classes_)

        score = (
            float(probabilities[classes.index(1)])
            if 1 in classes else 0.0
        )

        results[model_name] = score

    except Exception as e:
        st.error(f"Unable to load {display_name} model.")
        st.code(str(e))
        st.stop()

# DISPLAY MODEL SCORES
st.markdown("### 📊 Nutrition Category Model Outputs")

score_columns = st.columns(2)

for index, (model_name, display_name) in enumerate(
    model_categories.items()
):

    score = results[model_name]

    with score_columns[index % 2]:
        with st.container(border=True):
            st.markdown(f"**{display_name}**")
            st.progress(max(0.0, min(score, 1.0)))
            st.caption(
                f"Exploratory model score: {score * 100:.1f}%"
            )

st.info(
    "These are exploratory outputs from models trained on "
    "simulated data, not clinical probabilities or diagnoses."
)

st.divider()

# FOOD DATABASE
st.markdown("## 🥗 Your Food Recommendations")
st.write(
    "Food suggestions are selected using the nutrition categories "
    "identified by the model outputs."
)

try:
    food_data = pd.read_csv(DATA_PATH)

except Exception as e:
    st.error("Food database could not be loaded.")
    st.code(str(e))
    st.stop()

selected_categories = [
    category
    for category, score in results.items()
    if score >= 0.5
]

if not selected_categories:
    selected_categories = sorted(
        results,
        key=results.get,
        reverse=True
    )[:3]

recommended_foods = food_data[
    food_data["category"].isin(selected_categories)
].copy()

for category in selected_categories:

    display_name = model_categories[category]

    category_foods = recommended_foods[
        recommended_foods["category"] == category
    ]

    st.markdown(f"### 🌸 {display_name}")

    if category_foods.empty:
        st.info("No food suggestions available.")
        continue

    food_columns = st.columns(2)

    for index, (_, food) in enumerate(category_foods.iterrows()):

        with food_columns[index % 2]:
            with st.container(border=True):
                st.markdown(f"**🍽️ {food['food']}**")
                st.write(f"Suggested meal: {food['meal']}")
                st.caption(food["reason"])

st.divider()

# DAILY MEAL PLAN
st.markdown("## 📅 Your Personalized Daily Meal Plan")

st.write(
    "A daily meal arrangement created using the nutrition "
    "categories selected by your ML models."
)

meal_order = [
    "Breakfast",
    "Lunch",
    "Snack",
    "Dinner",
    "Throughout day"
]

meal_emojis = {
    "Breakfast": "🌅",
    "Lunch": "☀️",
    "Snack": "🍎",
    "Dinner": "🌙",
    "Throughout day": "💧"
}

meal_descriptions = {
    "Breakfast": "Start your day with a nutritious meal.",
    "Lunch": "Include vegetables, protein and fibre.",
    "Snack": "Choose a healthy snack between meals.",
    "Dinner": "Have a balanced and light dinner.",
    "Throughout day": "Drink water regularly during the day."
}

meal_foods = recommended_foods.copy()

meal_plan = {}

for meal in meal_order:

    meal_items = meal_foods[
        meal_foods["meal"].str.lower() == meal.lower()
    ]

    if meal_items.empty:
        continue

    meal_plan[meal] = meal_items

    st.markdown(f"### {meal_emojis[meal]} {meal}")
    st.caption(meal_descriptions[meal])

    columns = st.columns(2)

    for index, (_, food) in enumerate(meal_items.iterrows()):

        with columns[index % 2]:
            with st.container(border=True):
                st.markdown(f"**🥗 {food['food']}**")
                st.write(food["reason"])
                st.caption(
                    f"Category: {model_categories[food['category']]}"
                )

st.success("Your daily meal plan has been generated!")

st.divider()

# PDF REPORT
st.markdown("## 📄 Download Your Nutrition Report")

st.write(
    "Download your personal profile, symptom assessment, "
    "ML results and food recommendations as a PDF report."
)

def generate_pdf():

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=19,
        textColor=colors.HexColor("#8E3B70"),
        alignment=1,
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#8E3B70"),
        spaceBefore=12,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    story = []

    story.append(
        Paragraph(
            "PERSONALIZED MENSTRUAL NUTRITION REPORT",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Machine Learning Based Nutrition Recommendation System",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            f"Report Date: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            normal_style
        )
    )

    story.append(
        Paragraph(
            f"User Name: {escape(str(user_name))}",
            normal_style
        )
    )

    story.append(
        Paragraph(
            f"Email: {escape(str(email))}",
            normal_style
        )
    )

    story.append(Spacer(1, 15))

    # PROFILE
    story.append(Paragraph("1. Personal Profile", heading_style))

    profile_data = [
        ["Parameter", "Value"],
        ["Age", f"{int(p['age'])} years"],
        ["Height", f"{p['height']} cm"],
        ["Weight", f"{p['weight']} kg"],
        ["BMI", f"{p['bmi']:.2f}"],
        ["Sleep", f"{p['sleep_hours']} hours"],
        ["Water Intake", f"{p['water_intake']} litres"],
        ["Activity Level", str(p["activity_level"])],
        [
            "Stress Level",
            f"{stress_level}/5 ({stress_labels.get(stress_level, 'Moderate')})"
        ]
    ]

    table = Table(profile_data, colWidths=[220, 230])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#8E3B70")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    story.append(table)

    # SYMPTOMS
    story.append(
        Paragraph("2. Menstrual Symptom Assessment", heading_style)
    )

    symptom_data = [
        ["Symptom", "Recorded Value"],
        ["Cycle Phase", str(s["cycle_phase"]).title()],
        ["Flow Intensity", str(s["flow_intensity"])],
        ["Fatigue", str(s["fatigue"])],
        ["Cramps", str(s["cramps"])],
        ["Headache", str(s["headache"])],
        ["Bloating", str(s["bloating"])],
        ["Acne", str(s["acne"])],
        ["Sugar Cravings", str(s["sugar_cravings"])],
        ["Symptom Score", str(s["symptom_score"])]
    ]

    table = Table(symptom_data, colWidths=[220, 230])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#8E3B70")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(table)

    # ML RESULTS
    story.append(
        Paragraph("3. Machine Learning Results", heading_style)
    )

    model_data = [["Nutrition Category", "Model Score"]]

    for category, display_name in model_categories.items():
        model_data.append([
            display_name,
            f"{results[category] * 100:.1f}%"
        ])

    table = Table(model_data, colWidths=[300, 150])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#8E3B70")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(table)

    story.append(
        Paragraph(
            "Note: Model scores are exploratory outputs from models "
            "trained on simulated data. They are not clinical "
            "probabilities or medical diagnoses.",
            normal_style
        )
    )

    # FOOD RECOMMENDATIONS
    story.append(
        Paragraph("4. Food Recommendations", heading_style)
    )

    for category in selected_categories:

        category_foods = recommended_foods[
            recommended_foods["category"] == category
        ]

        story.append(
            Paragraph(
                escape(model_categories[category]),
                styles["Heading3"]
            )
        )

        for _, food in category_foods.iterrows():

            story.append(
                Paragraph(
                    f"<b>{escape(str(food['food']))}</b> - "
                    f"{escape(str(food['meal']))}<br/>"
                    f"{escape(str(food['reason']))}",
                    normal_style
                )
            )

            story.append(Spacer(1, 5))

    # DAILY MEAL PLAN
    story.append(
        Paragraph("5. Personalized Daily Meal Plan", heading_style)
    )

    for meal in meal_order:

        if meal not in meal_plan:
            continue

        story.append(
            Paragraph(escape(meal), styles["Heading3"])
        )

        for _, food in meal_plan[meal].iterrows():

            story.append(
                Paragraph(
                    f"- {escape(str(food['food']))}: "
                    f"{escape(str(food['reason']))}",
                    normal_style
                )
            )

    # DISCLAIMER
    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", color=colors.grey))

    story.append(
        Paragraph("6. Important Disclaimer", heading_style)
    )

    story.append(
        Paragraph(
            "This report provides general educational nutrition "
            "suggestions. The machine learning models were trained "
            "using simulated data and have not been clinically "
            "validated. This report does not provide medical "
            "diagnosis or treatment. Consult a qualified healthcare "
            "professional or registered dietitian for personalized "
            "medical advice. Consider allergies and dietary "
            "restrictions before consuming suggested foods.",
            normal_style
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "Generated by Personalized Menstrual Nutrition "
            "Recommendation System using ML and GAN.",
            styles["Italic"]
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


try:

    pdf_bytes = generate_pdf()

    st.download_button(
        label="📥 Download My Nutrition Report (PDF)",
        data=pdf_bytes,
        file_name="My_Menstrual_Nutrition_Report.pdf",
        mime="application/pdf",
        use_container_width=True
    )

except Exception as e:
    st.error("Unable to generate PDF report.")
    st.code(str(e))

st.divider()

st.info(
    "These food suggestions are educational and are not "
    "a substitute for professional medical or dietitian advice."
)

# NAVIGATION
st.markdown("### 🧭 Quick Navigation")

col1, col2 = st.columns(2)

with col1:
    if st.button("🌷 Edit Symptoms", use_container_width=True):
        st.switch_page("pages/4_Symptoms.py")

with col2:
    if st.button("🏠 Back to Dashboard", use_container_width=True):
        st.switch_page("pages/2_Dashboard.py")

st.caption(
    "Personalized Nutrition Recommendation using ML and GAN"
)
