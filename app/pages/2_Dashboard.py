
import streamlit as st

st.set_page_config(
    page_title="Menstrual Nutrition Dashboard",
    page_icon="🌸",
    layout="wide"
)

# LOGIN CHECK
if not st.session_state.get("logged_in", False):
    st.warning("Please login first.")
    st.switch_page("pages/1_Login.py")
    st.stop()

user_name = st.session_state.get("user_name", "User")

# CUSTOM CSS
st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #fff7fb 0%, #f7f4ff 100%);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #49334f;
    margin-bottom: 5px;
}

.subtitle {
    color: #77677c;
    font-size: 16px;
}

.welcome-box {
    background: linear-gradient(120deg, #f8c8dc, #e6d5fa);
    padding: 30px;
    border-radius: 18px;
    margin-top: 20px;
    margin-bottom: 30px;
    box-shadow: 0 5px 15px rgba(120, 80, 120, 0.08);
}

.welcome-box h2 {
    color: #50334f;
    font-size: 27px;
    margin-bottom: 8px;
}

.welcome-box p {
    color: #654d67;
    font-size: 16px;
    margin-bottom: 0;
}

.section-heading {
    color: #49334f;
    font-size: 27px;
    font-weight: 750;
    margin-top: 25px;
    margin-bottom: 15px;
}

.feature-card {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #f0dfeb;
    min-height: 155px;
    box-shadow: 0 4px 14px rgba(100, 60, 100, 0.06);
    margin-bottom: 12px;
}

.feature-card h3 {
    color: #593e62;
    font-size: 20px;
    margin-bottom: 12px;
}

.feature-card p {
    color: #756b79;
    font-size: 14px;
}

.research-card {
    background: linear-gradient(120deg, #eee6ff, #fce8f2);
    padding: 24px;
    border-radius: 16px;
    margin-top: 15px;
    margin-bottom: 12px;
}

.research-card h3 {
    color: #503b62;
}

.research-card p {
    color: #71627a;
}

.stButton > button {
    border-radius: 10px;
    border: 1px solid #d9b9d5;
    color: #69456c;
    background-color: white;
    font-weight: 600;
    min-height: 43px;
    transition: 0.2s;
}

.stButton > button:hover {
    background-color: #f8e6f2;
    border-color: #c58cbb;
    color: #50334f;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 16px;
    border-radius: 12px;
    border: 1px solid #f0dfeb;
}

.footer {
    text-align: center;
    color: #95859a;
    font-size: 13px;
    padding-top: 25px;
}

</style>
""", unsafe_allow_html=True)


# HEADER
st.markdown(
    '<div class="main-title">🌸 Menstrual Nutrition Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your personal menstrual health and nutrition companion</div>',
    unsafe_allow_html=True
)


# WELCOME SECTION
st.markdown(f"""
<div class="welcome-box">
    <h2>Welcome back, {user_name}! 💗</h2>
    <p>
        Take care of your health with personalized nutrition
        recommendations and menstrual symptom insights.
    </p>
</div>
""", unsafe_allow_html=True)


# APPLICATION OVERVIEW
st.markdown(
    '<div class="section-heading">✨ Explore Your Application</div>',
    unsafe_allow_html=True
)

# FIRST ROW
col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="feature-card">
        <h3>👤 Personal Profile</h3>
        <p>
            Manage your age, BMI, sleep, water intake,
            stress level and lifestyle information.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Open My Profile →", use_container_width=True):
        st.switch_page("pages/3_Profile.py")


with col2:
    st.markdown("""
    <div class="feature-card">
        <h3>🌷 Symptom Assessment</h3>
        <p>
            Record menstrual symptoms such as cramps,
            fatigue, headache, bloating and other details.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Check My Symptoms →", use_container_width=True):
        st.switch_page("pages/4_Symptoms.py")


# SECOND ROW
col3, col4 = st.columns(2)

with col3:
    st.markdown("""
    <div class="feature-card">
        <h3>🍎 Nutrition Recommendations</h3>
        <p>
            Explore personalized food suggestions and
            a daily meal plan based on your profile and symptoms.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("View Recommendations →", use_container_width=True):
        st.switch_page("pages/5_Recommendations.py")


with col4:
    st.markdown("""
    <div class="feature-card">
        <h3>📊 Model Performance</h3>
        <p>
            Explore machine learning evaluation metrics,
            performance charts and SHAP explanations.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("View Model Analysis →", use_container_width=True):
        st.switch_page("pages/6_Model_Performance.py")


# RESEARCH SECTION
st.markdown("""
<div class="research-card">
    <h3>🔬 Research & Model Analysis</h3>
    <p>
        This application uses Machine Learning and GAN-based
        synthetic data generation to explore personalized
        nutrition recommendations for menstrual health.
    </p>
</div>
""", unsafe_allow_html=True)


# LOGOUT
st.divider()

left, right = st.columns([5, 1])

with left:
    st.caption("Personalized Nutrition Recommendation using Machine Learning and GAN")

with right:
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.clear()
        st.switch_page("pages/1_Login.py")

st.markdown("""
<div class="footer">
    Menstrual Nutrition Recommendation System | Final Year Project
</div>
""", unsafe_allow_html=True)
