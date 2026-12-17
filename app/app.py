
import streamlit as st

st.set_page_config(
    page_title="Menstrual Nutrition System",
    page_icon="🌸",
    layout="wide"
)

# CHECK LOGIN STATUS
logged_in = st.session_state.get("logged_in", False)

# CUSTOM PAGE NAVIGATION
if logged_in:

    pages = {
        "Main Menu": [
            st.Page(
                "pages/2_Dashboard.py",
                title="Dashboard",
                icon="🏠",
                default=True
            ),
            st.Page(
                "pages/3_Profile.py",
                title="Profile",
                icon="👤"
            ),
            st.Page(
                "pages/4_Symptoms.py",
                title="Symptoms",
                icon="🌷"
            ),
            st.Page(
                "pages/5_Recommendations.py",
                title="Recommendations",
                icon="🍎"
            ),
            st.Page(
                "pages/6_Model_Performance.py",
                title="Model Performance",
                icon="📊"
            )
        ]
    }

else:

    pages = {
        "Account": [
            st.Page(
                "pages/0_Register.py",
                title="Register",
                icon="📝",
                default=True
            ),
            st.Page(
                "pages/1_Login.py",
                title="Login",
                icon="🔐"
            )
        ]
    }

# RUN SELECTED PAGE
selected_page = st.navigation(pages)
selected_page.run()
