
import streamlit as st

from engines.issue_detector import detect_issues
from engines.recommender import generate_recommendations



st.markdown("""
<style>
    div[data-testid="stButton"] { margin-bottom: 1rem; }
    div[data-testid="stButton"] button { min-height: 2.7rem; }
    div[data-testid="stFormSubmitButton"] { margin-top: 0.5rem; }
</style>
""", unsafe_allow_html=True)

st.button(
    "Home",
    icon=":material/home:",
    on_click=st.switch_page,
    args=(st.session_state["home_page_object"],)
)


@st.cache_data(show_spinner="Analyzing your dataset...")
def analyze_issues(df):
    return detect_issues(df)


@st.cache_data(show_spinner="Generating recommendations...")
def analyze_recommendations(df):
    return generate_recommendations(df)


st.title("Issue Detection")
st.caption("Identify data quality problems and review recommended actions.")

if "df" not in st.session_state:
    st.warning("Please upload a dataset from the Home page.")
    st.stop()

df = st.session_state["df"]

with st.spinner("Analyzing dataset..."):
    issues = analyze_issues(df)
    recommendations = analyze_recommendations(df)

st.subheader("Detected Issues")

if issues.empty:
    st.success("No data quality issues detected.")
else:
    st.warning(f"{len(issues)} issues detected.")

    if "Affected Rows" in issues.columns:
        issues = issues.drop(columns=["Affected Rows"])

    st.dataframe(issues, use_container_width=True)

st.divider()

st.subheader("Cleaning Recommendations")

if recommendations.empty:
    st.success("No cleaning recommendations at the moment.")
else:
    st.dataframe(recommendations, use_container_width=True)
