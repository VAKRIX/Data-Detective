
import streamlit as st
import pandas as pd
from io import BytesIO

from engines.issue_detector import detect_issues


st.set_page_config(
    page_title="Reports & Exports | Data Detective",
    layout="wide",
)


st.markdown("""
<style>
    div[data-testid="stButton"] { margin-bottom: 1rem; }
    div[data-testid="stButton"] button { min-height: 2.7rem; }
    div[data-testid="stFormSubmitButton"] { margin-top: 0.5rem; }
</style>
""", unsafe_allow_html=True)


if "home_page_object" in st.session_state:
    st.button(
        "Home",
        icon=":material/home:",
        on_click=st.switch_page,
        args=(st.session_state["home_page_object"],)
    )


@st.cache_data(show_spinner=False)
def get_issues(df):
    return detect_issues(df)


def calculate_data_quality_score(df):
    total_cells = df.shape[0] * df.shape[1]

    if total_cells == 0:
        completeness_ratio = 1.0
    else:
        missing_cells = int(df.isna().sum().sum())
        completeness_ratio = 1 - (missing_cells / total_cells)

    if len(df) == 0:
        uniqueness_ratio = 1.0
    else:
        duplicate_rows = int(df.duplicated().sum())
        uniqueness_ratio = 1 - (duplicate_rows / len(df))

    completeness_ratio = max(0.0, min(1.0, completeness_ratio))
    uniqueness_ratio = max(0.0, min(1.0, uniqueness_ratio))

    score = 100 * (
        0.7 * completeness_ratio
        + 0.3 * uniqueness_ratio
    )

    return round(score, 1)


@st.cache_data(show_spinner=False)
def create_excel_report(
    original_df,
    cleaned_df,
    issues_before,
    issues_after,
    validation_results,
    quality_score
):
    report_buffer = BytesIO()

    summary = pd.DataFrame({
        "Metric": [
            "Data Quality Score",
            "Original Rows",
            "Final Rows",
            "Issues Before",
            "Issues After"
        ],
        "Value": [
            f"{quality_score}/100",
            len(original_df),
            len(cleaned_df),
            len(issues_before),
            len(issues_after)
        ]
    })

    with pd.ExcelWriter(report_buffer, engine="openpyxl") as writer:

        summary.to_excel(
            writer,
            sheet_name="Data Quality Summary",
            index=False
        )

        validation_results.to_excel(
            writer,
            sheet_name="Validation Results",
            index=False
        )

    return report_buffer.getvalue()


# ==================================================
# Page Header
# ==================================================

st.title("Reports & Exports")

st.caption(
    "Export your dataset and generate detailed data quality reports."
)


# ==================================================
# Dataset
# ==================================================

if "df" not in st.session_state:
    st.warning("Please upload a dataset from the Home page.")
    st.stop()


df = st.session_state["df"]

cleaned_df = st.session_state.get(
    "working_df",
    st.session_state.get("cleaned_df", df)
)

validation_results = pd.DataFrame(
    st.session_state.get("validation_results", [])
)


if validation_results.empty and st.session_state.get("validation_rules"):
    from engines.validator import validate_dataset

    validation_results = validate_dataset(
        cleaned_df,
        st.session_state["validation_rules"]
    )


if "cleaned_df" not in st.session_state:
    st.info(
        "No cleaning process was performed. "
        "Your original dataset will be used for the reports and exports."
    )


# ==================================================
# Prepare Report Data
# ==================================================

with st.spinner("Preparing report data..."):

    issues_before = get_issues(df)
    issues_after = get_issues(cleaned_df)


# ==================================================
# Data Quality Summary
# ==================================================

st.subheader("Data Quality Summary")

quality_score = calculate_data_quality_score(cleaned_df)

st.metric(
    "Data Quality Score",
    f"{quality_score}/100"
)

st.caption(
    "Calculated as 70% completeness (non-missing cells) "
    "+ 30% uniqueness (non-duplicate rows). "
    "This is a simplified quality indicator, not a universal standard."
)


with st.container(border=True):

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Original Rows",
        f"{len(df):,}"
    )

    col2.metric(
        "Final Rows",
        f"{len(cleaned_df):,}"
    )

    col3.metric(
        "Issues Before",
        f"{len(issues_before):,}"
    )

    col4.metric(
        "Issues After",
        f"{len(issues_after):,}"
    )


# ==================================================
# Validation Results
# ==================================================

st.subheader("Validation Results")

if validation_results.empty:
    st.caption("No validation results available yet.")
else:
    st.dataframe(
        validation_results,
        use_container_width=True,
        hide_index=True
    )


st.divider()


# ==================================================
# Data Quality Report
# ==================================================

st.subheader("Data Quality Report")

st.caption(
    "Generate a detailed Excel report containing your data quality analysis."
)


with st.container(border=True):

    with st.spinner("Generating Excel report..."):

        report_data = create_excel_report(
            df,
            cleaned_df,
            issues_before,
            issues_after,
            validation_results,
            quality_score
        )

    st.download_button(
        "Download Quality Report",
        data=report_data,
        file_name="data_quality_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True
    )
