
import uuid
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import streamlit as st

from engines.cleaner import (
    remove_duplicates,
    fill_missing_values,
    standardize_text,
    convert_data_types,
    fix_date_formats,
    handle_outliers,
)

from engines.issue_detector import detect_issues
from engines.recommender import generate_recommendations


st.set_page_config(
    page_title="Data Cleaning | Data Detective",
    layout="wide",
)


@st.cache_resource
def get_cleaning_manager():
    return {
        "executor": ThreadPoolExecutor(max_workers=2),
        "jobs": {},
    }


cleaning_manager = get_cleaning_manager()


st.markdown("""
<style>
    div[data-testid="stButton"] button {
        min-height: 2.6rem;
    }

    div[data-testid="stMetric"] {
        padding: 8px;
    }

    div[data-testid="stCheckbox"] {
        padding: 2px 0;
    }
</style>
""", unsafe_allow_html=True)


if "home_page_object" in st.session_state:
    st.button(
        "Home",
        icon=":material/home:",
        on_click=st.switch_page,
        args=(st.session_state["home_page_object"],)
    )


st.title("Data Cleaning")

st.caption(
    "All changes are applied to a separate working copy, "
    "Your original uploaded dataset remains unchanged."
)


if "df" not in st.session_state:
    st.warning("Please upload a dataset from the Home page.")
    st.stop()


source_df = st.session_state["df"]

if not isinstance(source_df, pd.DataFrame):
    st.error("The uploaded dataset is not a valid DataFrame.")
    st.stop()


defaults = {
    "working_df": source_df.copy(deep=True),
    "working_source_token": None,
    "cleaning_revision": 0,
    "cleaning_operation": "Remove Duplicate Rows",
    "last_cleaning_result": None,
    "cleaning_job_id": None,
    "cleaning_job_error": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


source_token = (
    f"{st.session_state.get('file_hash', str(id(source_df)))}:"
    f"{st.session_state.get('active_sheet_name', 'csv')}"
)


if st.session_state["working_source_token"] != source_token:

    st.session_state["working_df"] = source_df.copy(deep=True)
    st.session_state["working_source_token"] = source_token
    st.session_state["cleaning_revision"] = 0
    st.session_state["cleaning_operation"] = "Remove Duplicate Rows"
    st.session_state["last_cleaning_result"] = None

    old_job_id = st.session_state.get("cleaning_job_id")

    if old_job_id:
        old_job = cleaning_manager["jobs"].get(old_job_id)

        if old_job is not None:
            old_job["stale"] = True

    st.session_state["cleaning_job_id"] = None

    for key in list(st.session_state.keys()):

        if (
            key.startswith("column_checkbox_")
            or key.startswith("operation_checkbox_")
            or key.startswith("fill_method_")
            or key.startswith("fill_custom_")
        ):
            del st.session_state[key]

        elif key in {
            "target_type",
            "dayfirst",
            "outlier_treatment",
        }:
            del st.session_state[key]


working_df = st.session_state["working_df"]


# ==================================================
# Background Job Recovery
# ==================================================

job_id = st.session_state.get("cleaning_job_id")

if job_id:

    job = cleaning_manager["jobs"].get(job_id)

    if job is not None:

        if job.get("source_token") != source_token:
            st.session_state["cleaning_job_id"] = None

        elif job["future"].done() and not job.get("applied", False):

            try:
                result = job["future"].result()

                if (
                    job.get("source_token") == source_token
                    and st.session_state["working_source_token"] == source_token
                ):

                    st.session_state["working_df"] = result["dataframe"]

                    st.session_state["cleaning_revision"] += 1

                    st.session_state["last_cleaning_result"] = {
                        "operations": result["operations"],
                        "count": result["count"],
                        "logs": result["logs"],
                    }

                    job["applied"] = True

                st.session_state["cleaning_job_id"] = None
                cleaning_manager["jobs"].pop(job_id, None)

            except Exception as exc:

                st.session_state["cleaning_job_error"] = str(exc)
                st.session_state["cleaning_job_id"] = None

                cleaning_manager["jobs"].pop(job_id, None)


# ==================================================
# Cleaning Operations
# ==================================================

OPERATION_OPTIONS = [
    "Remove Duplicate Rows",
    "Fill Missing Values",
    "Standardize Text Values",
    "Convert Data Types",
    "Fix Date Formats",
    "Handle Outliers",
]


EXPLANATIONS = {
    "Remove Duplicate Rows":
        "Removes completely identical rows while keeping the first occurrence.",

    "Fill Missing Values":
        "Fills missing numeric, text, categorical, and date values using your selected method for each column.",

    "Standardize Text Values":
        "Removes unnecessary spaces and standardizes case-only text variations. Email columns are skipped.",

    "Convert Data Types":
        "Converts selected columns to Numeric, Date/Time, or Text.",

    "Fix Date Formats":
        "Parses selected columns as dates using your chosen day/month interpretation.",

    "Handle Outliers":
        "Detects numeric outliers using the 1.5 × IQR rule and lets you cap them or set them as missing.",
}


# ==================================================
# Build Recommendations
# ==================================================

def build_cleaning_recommendations(df, detected, generated):

    recommendations = []

    def safe_count(value):
        try:
            if pd.isna(value):
                return 0
            return int(value)
        except (TypeError, ValueError):
            return 0

    def add(
        operation,
        columns,
        count,
        reason,
        priority="Review",
        issue=None
    ):

        valid_columns = [
            col for col in columns
            if col in df.columns
        ]

        recommendations.append({
            "operation": operation,
            "columns": valid_columns,
            "count": safe_count(count),
            "reason": str(reason),
            "priority": str(priority),
            "issue": issue or operation,
        })

    if detected is not None and not detected.empty:

        for _, row in detected.iterrows():

            issue = str(row.get("Issue Type", ""))
            column = row.get("Column")
            count = safe_count(row.get("Affected Rows", 0))
            description = str(row.get("Description", ""))

            valid_column = (
                isinstance(column, str)
                and column in df.columns
            )

            if issue == "Duplicate Rows":

                add(
                    "Remove Duplicate Rows",
                    [],
                    count,
                    description,
                    "High",
                    issue
                )

            elif issue in {
                "Missing Values (Numeric)",
                "Missing Values (Text)",
            } and valid_column:

                add(
                    "Fill Missing Values",
                    [column],
                    count,
                    description + " Choose a suitable filling method.",
                    "High",
                    issue
                )

            elif issue == "Inconsistent Text" and valid_column:

                if "email" not in str(column).lower():

                    add(
                        "Standardize Text Values",
                        [column],
                        count,
                        description,
                        "Medium",
                        issue
                    )

            elif issue == "Potential Outliers" and valid_column:

                if pd.api.types.is_numeric_dtype(df[column]):

                    add(
                        "Handle Outliers",
                        [column],
                        count,
                        description + " Review the treatment before applying.",
                        "Review",
                        issue
                    )

            elif issue == "Numeric Stored as Text" and valid_column:

                add(
                    "Convert Data Types",
                    [column],
                    count,
                    description + " Suggested target type: Numeric.",
                    "Medium",
                    issue
                )

            elif issue == "Date Values Stored as Text" and valid_column:

                add(
                    "Fix Date Formats",
                    [column],
                    count,
                    description + " Review day/month interpretation.",
                    "Medium",
                    issue
                )

    if generated is not None and not generated.empty:

        for _, row in generated.iterrows():

            issue = str(row.get("Issue", ""))
            recommendation = str(row.get("Recommendation", ""))
            count = safe_count(row.get("Affected Records", 0))
            priority = str(row.get("Priority", "Review"))

            if issue.startswith("Inconsistent Text in "):

                column = issue.replace(
                    "Inconsistent Text in ", "", 1
                )

                exists = any(
                    item["operation"] == "Standardize Text Values"
                    and column in item["columns"]
                    for item in recommendations
                )

                if (
                    column in df.columns
                    and not exists
                    and "email" not in str(column).lower()
                ):

                    add(
                        "Standardize Text Values",
                        [column],
                        count,
                        recommendation,
                        priority,
                        "Inconsistent Text"
                    )

            elif issue.startswith("Negative Values in "):

                column = issue.replace(
                    "Negative Values in ", "", 1
                )

                exists = any(
                    item["issue"] == "Negative Values"
                    and column in item["columns"]
                    for item in recommendations
                )

                if column in df.columns and not exists:

                    add(
                        "Manual Review",
                        [column],
                        count,
                        recommendation,
                        priority,
                        "Negative Values"
                    )

    unique = []
    seen = set()

    for item in recommendations:

        key = (
            item["operation"],
            tuple(map(str, item["columns"])),
            item["issue"],
        )

        if key not in seen:
            seen.add(key)
            unique.append(item)

    return unique


@st.cache_data(show_spinner=False)
def analyze_dataset(df):

    detected = detect_issues(df)
    generated = generate_recommendations(df)

    recommendations = build_cleaning_recommendations(
        df,
        detected,
        generated
    )

    return detected, generated, recommendations


detected_issues, generated_recommendations, recommendations = (
    analyze_dataset(working_df)
)




# ==================================================
# Recommendation Helpers
# ==================================================

def get_operation_recommendations(operation):

    return [
        item for item in recommendations
        if item["operation"] == operation
    ]


def get_recommended_columns(operation):

    result = []

    for item in get_operation_recommendations(operation):

        for column in item["columns"]:

            if column not in result:
                result.append(column)

    return result


# ==================================================
# Problem Columns
# ==================================================

duplicate_count = int(working_df.duplicated().sum())

missing_columns = [
    col for col in working_df.columns
    if working_df[col].isna().any()
]

missing_numeric_columns = [
    col for col in working_df.columns
    if (
        pd.api.types.is_numeric_dtype(working_df[col])
        and working_df[col].isna().any()
    )
]

inconsistent_text_columns = get_recommended_columns(
    "Standardize Text Values"
)

date_problem_columns = get_recommended_columns(
    "Fix Date Formats"
)

outlier_problem_columns = get_recommended_columns(
    "Handle Outliers"
)


# ==================================================
# Choose Cleaning Operations
# ==================================================

st.subheader("Choose Cleaning Operation")

selected_operations = []

for op in OPERATION_OPTIONS:

    recommended = bool(get_operation_recommendations(op))

    label = f"⭐ {op} — Recommended" if recommended else op

    if st.checkbox(
        label,
        key=f"operation_checkbox_{op}",
    ):
        selected_operations.append(op)

if not selected_operations:
    st.info("Select one or more cleaning operations.")

st.divider()


# ==================================================
# Checkbox Column Selector
# ==================================================

def checkbox_column_selector(
    label,
    eligible,
    recommended=None,
    operation_name=None
):

    recommended = recommended or []

    st.markdown(f"**{label}**")

    selected = []

    if not eligible:
        st.warning("No eligible columns available.")
        return selected

    revision = st.session_state["cleaning_revision"]

    left, right = st.columns(2)

    for index, column in enumerate(eligible):

        checkbox_key = (
            f"column_checkbox_{revision}_"
            f"{operation_name}_{column}"
        )

        default_value = (
            column in recommended
            if recommended
            else False
        )

        if checkbox_key not in st.session_state:
            st.session_state[checkbox_key] = default_value

        container = left if index % 2 == 0 else right

        with container:

            checked = st.checkbox(
                str(column),
                key=checkbox_key,
            )

        if checked:
            selected.append(column)

    if recommended:

        st.caption(
            "Recommended columns are checked by default. "
            "You can change the selection."
        )

    return selected


# ==================================================
# Missing Value Column Type
# ==================================================

def get_column_data_type(series):

    if pd.api.types.is_datetime64_any_dtype(series):
        return "Date/Time"

    if pd.api.types.is_numeric_dtype(series):
        return "Numeric"

    return "Text"


# ==================================================
# Operation Settings
# ==================================================

operation_configs = {}

for operation in selected_operations:

    with st.expander(
        f"⚙️ {operation}",
        expanded=True,
    ):

        st.info(EXPLANATIONS[operation])

        operation_recommendations = get_operation_recommendations(
            operation
        )

        recommended_columns = get_recommended_columns(
            operation
        )

        if operation == "Remove Duplicate Rows":

            if duplicate_count == 0:
                st.success(
                    "No duplicate rows found. "
                    "Your dataset has no duplicate records."
                )
            else:
                st.warning(
                    f"{duplicate_count:,} duplicate rows found. "
                    "They can be removed."
                )

        elif operation == "Fill Missing Values":

            if not missing_columns:
                st.success(
                    "No missing values found in your dataset."
                )

        elif operation == "Standardize Text Values":

            if not inconsistent_text_columns:
                st.info(
                    "No inconsistent text values were detected. "
                    "There are no recommended columns to standardize."
                )

        elif operation == "Fix Date Formats":

            if not date_problem_columns:
                st.info(
                    "No date format problems were detected. "
                    "There are no recommended columns to fix."
                )

        elif operation == "Handle Outliers":

            if not outlier_problem_columns:
                st.info(
                    "No potential outliers were detected. "
                    "There are no recommended columns to process."
                )

        if operation_recommendations:

            for item in operation_recommendations:

                st.markdown(
                    f"**{item['issue']}** · "
                    f"Priority: {item['priority']} · "
                    f"Affected rows: {item['count']:,}"
                )

                st.caption(item["reason"])

        elif operation not in {
            "Remove Duplicate Rows",
            "Fill Missing Values",
            "Standardize Text Values",
            "Fix Date Formats",
            "Handle Outliers",
        }:
            st.caption("No specific recommendation for this operation.")

        selected_columns = []
        options = {}

        if operation == "Remove Duplicate Rows":

            st.caption(
                "Checks all columns and keeps the first identical row."
            )

            selected_columns = list(working_df.columns)

        elif operation == "Fill Missing Values":

            selected_columns = checkbox_column_selector(
                "Select columns containing missing values",
                missing_columns,
                missing_columns,
                operation,
            )

            methods = {}
            custom_values = {}

            if selected_columns:

                st.markdown("#### Filling Methods")

                for column in selected_columns:

                    data_type = get_column_data_type(
                        working_df[column]
                    )

                    st.markdown(
                        f"**{column}** · {data_type}"
                    )

                    if data_type == "Numeric":
                        method_options = [
                            "Mean",
                            "Median",
                            "Mode",
                            "Custom Value",
                        ]

                    elif data_type == "Date/Time":
                        method_options = [
                            "Mode",
                            "Custom Value",
                            "Leave Missing",
                        ]

                    else:
                        method_options = [
                            "Mode",
                            "Custom Value",
                            "Leave Missing",
                        ]

                    method = st.selectbox(
                        f"Method for {column}",
                        method_options,
                        key=(
                            f"fill_method_{st.session_state['cleaning_revision']}_"
                            f"{column}"
                        ),
                    )

                    methods[column] = method

                    if method == "Custom Value":

                        if data_type == "Numeric":

                            custom_values[column] = st.text_input(
                                f"Custom numeric value for {column}",
                                key=(
                                    f"fill_custom_{st.session_state['cleaning_revision']}_"
                                    f"{column}"
                                ),
                                placeholder="Enter a number",
                            )

                        elif data_type == "Date/Time":

                            custom_values[column] = st.text_input(
                                f"Custom date for {column}",
                                key=(
                                    f"fill_custom_{st.session_state['cleaning_revision']}_"
                                    f"{column}"
                                ),
                                placeholder="YYYY-MM-DD",
                            )

                        else:

                            custom_values[column] = st.text_input(
                                f"Custom text for {column}",
                                key=(
                                    f"fill_custom_{st.session_state['cleaning_revision']}_"
                                    f"{column}"
                                ),
                                placeholder="Enter a value",
                            )

                options["methods"] = methods
                options["custom_values"] = custom_values

        elif operation == "Standardize Text Values":

            eligible = [
                col for col in working_df.select_dtypes(
                    include=["object", "string"]
                ).columns
                if "email" not in str(col).lower()
            ]

            if inconsistent_text_columns:
                selected_columns = checkbox_column_selector(
                    "Select text columns to standardize",
                    eligible,
                    recommended_columns,
                    operation,
                )

        elif operation == "Convert Data Types":

            selected_columns = checkbox_column_selector(
                "Select columns to convert",
                list(working_df.columns),
                recommended_columns,
                operation,
            )

            suggested_type = "Numeric"

            if any(
                item["issue"] == "Date Values Stored as Text"
                for item in operation_recommendations
            ):
                suggested_type = "Date/Time"

            options["target_type"] = st.selectbox(
                "Target type",
                ["Numeric", "Date/Time", "Text"],
                index=["Numeric", "Date/Time", "Text"].index(
                    suggested_type
                ),
                key=f"target_type_{operation}",
            )

        elif operation == "Fix Date Formats":

            if date_problem_columns:
                selected_columns = checkbox_column_selector(
                    "Select date columns",
                    date_problem_columns,
                    recommended_columns,
                    operation,
                )

            options["dayfirst"] = st.checkbox(
                "Interpret dates as day/month/year",
                value=True,
                key=f"dayfirst_{operation}",
            )

        elif operation == "Handle Outliers":

            if outlier_problem_columns:
                selected_columns = checkbox_column_selector(
                    "Select numeric columns",
                    outlier_problem_columns,
                    recommended_columns,
                    operation,
                )

            options["outlier_treatment"] = st.radio(
                "Treatment",
                ["Cap", "Set missing"],
                horizontal=True,
                key=f"outlier_treatment_{operation}",
            )

        operation_configs[operation] = {
            "columns": list(selected_columns),
            "options": options,
        }


# ==================================================
# Apply Operation Function
# ==================================================

def apply_operation(frame, op, cols, options):

    if op == "Remove Duplicate Rows":

        out, count = remove_duplicates(frame)

        log = [{
            "Operation": op,
            "Column": "Entire dataset",
            "Changes": count,
            "Reason": "Removed exact duplicate rows.",
        }]

    elif op == "Fill Missing Values":

        out, count, details = fill_missing_values(
            frame,
            columns=cols,
            numeric_only=False,
            methods=options.get("methods", {}),
            custom_values=options.get("custom_values", {}),
        )

        log = details

    elif op == "Standardize Text Values":

        out, count, details = standardize_text(
            frame,
            columns=cols,
            return_details=True,
        )

        log = details

    elif op == "Convert Data Types":

        out, count, details = convert_data_types(
            frame,
            cols,
            options["target_type"],
        )

        log = details

    elif op == "Fix Date Formats":

        out, count, details = fix_date_formats(
            frame,
            cols,
            dayfirst=options["dayfirst"],
        )

        log = details

    elif op == "Handle Outliers":

        out, count, details = handle_outliers(
            frame,
            cols,
            method="IQR",
            treatment=options["outlier_treatment"],
        )

        log = details

    else:

        raise ValueError("Unknown cleaning operation.")

    if not log:

        log = [{
            "Operation": op,
            "Column": "-",
            "Changes": 0,
            "Reason": "No applicable changes were found.",
        }]

    return out, count, log


# ==================================================
# Background Cleaning Worker
# ==================================================

def run_cleaning_job(frame, operations, configs):

    result_df = frame.copy(deep=True)

    total_changes = 0
    completed_operations = []
    cleaning_logs = []

    for operation in operations:

        config = configs[operation]

        result_df, result_count, result_log = apply_operation(
            result_df,
            operation,
            config["columns"],
            config["options"],
        )

        total_changes += result_count
        completed_operations.append(operation)
        cleaning_logs.extend(result_log)

    return {
        "dataframe": result_df,
        "count": total_changes,
        "operations": completed_operations,
        "logs": cleaning_logs,
    }


# ==================================================
# Apply Cleaning
# ==================================================

st.divider()
st.subheader("Apply Cleaning")


def start_cleaning():

    new_job_id = str(uuid.uuid4())

    frame_copy = st.session_state["working_df"].copy(deep=True)

    selected_ops = list(selected_operations)

    configs_copy = {
        operation: {
            "columns": list(config["columns"]),
            "options": {
                **config["options"],
                "methods": dict(config["options"].get("methods", {})),
                "custom_values": dict(
                    config["options"].get("custom_values", {})
                ),
            },
        }
        for operation, config in operation_configs.items()
        if operation in selected_ops
    }

    token = st.session_state["working_source_token"]

    future = cleaning_manager["executor"].submit(
        run_cleaning_job,
        frame_copy,
        selected_ops,
        configs_copy,
    )

    cleaning_manager["jobs"][new_job_id] = {
        "future": future,
        "source_token": token,
        "applied": False,
        "stale": False,
    }

    st.session_state["cleaning_job_id"] = new_job_id
    st.rerun()


job_id = st.session_state.get("cleaning_job_id")

if job_id and job_id in cleaning_manager["jobs"]:

    st.info(
        "Cleaning is running in the background. "
        "You can navigate to other sections."
    )

else:

    st.caption(
        "Select your operations and columns. "
        "Cleaning starts only after clicking the button."
    )

    is_valid = bool(selected_operations)

    for operation in selected_operations:

        config = operation_configs[operation]

        if operation == "Remove Duplicate Rows":
            continue

        if operation == "Fill Missing Values":
            eligible_columns = missing_columns

        elif operation == "Standardize Text Values":
            eligible_columns = inconsistent_text_columns

        elif operation == "Fix Date Formats":
            eligible_columns = date_problem_columns

        elif operation == "Handle Outliers":
            eligible_columns = outlier_problem_columns

        else:
            eligible_columns = list(working_df.columns)

        if eligible_columns and not config["columns"]:

            is_valid = False

            st.warning(
                f"Select at least one column for: {operation}"
            )

        if operation == "Fill Missing Values":

            for column, method in config["options"].get(
                "methods", {}
            ).items():

                if method == "Custom Value":

                    value = config["options"].get(
                        "custom_values", {}
                    ).get(column, "")

                    if not str(value).strip():

                        is_valid = False

                        st.warning(
                            f"Enter a custom value for: {column}"
                        )


    if st.button(
        "Apply Cleaning",
        type="primary",
        use_container_width=True,
        disabled=not is_valid,
    ):

        try:
            start_cleaning()

        except Exception as exc:
            st.error(f"Could not start cleaning: {exc}")


if st.session_state.get("cleaning_job_error"):

    st.error(
        f"Background cleaning failed: "
        f"{st.session_state['cleaning_job_error']}"
    )

    st.session_state["cleaning_job_error"] = None


# ==================================================
# Background Job Polling
# ==================================================

@st.fragment(run_every="1s")
def monitor_cleaning_job():

    current_job_id = st.session_state.get("cleaning_job_id")

    if not current_job_id:
        return

    job = cleaning_manager["jobs"].get(current_job_id)

    if job is None:
        return

    if job.get("source_token") != st.session_state.get(
        "working_source_token"
    ):
        st.session_state["cleaning_job_id"] = None
        return

    future = job["future"]

    if not future.done():

        st.info("Cleaning is running in the background...")
        return

    if job.get("applied", False):
        return

    try:

        result = future.result()

        if (
            job.get("source_token")
            == st.session_state.get("working_source_token")
        ):

            st.session_state["working_df"] = result["dataframe"]

            st.session_state["cleaning_revision"] += 1

            st.session_state["last_cleaning_result"] = {
                "operations": result["operations"],
                "count": result["count"],
                "logs": result["logs"],
            }

            job["applied"] = True

        st.session_state["cleaning_job_id"] = None
        cleaning_manager["jobs"].pop(current_job_id, None)

        st.rerun()

    except Exception as exc:

        st.session_state["cleaning_job_error"] = str(exc)
        st.session_state["cleaning_job_id"] = None

        cleaning_manager["jobs"].pop(current_job_id, None)

        st.rerun()


monitor_cleaning_job()


# ==================================================
# Last Cleaning Result
# ==================================================

last_result = st.session_state.get("last_cleaning_result")

if last_result:

    st.success(
        f"Last completed operations: "
        f"{', '.join(last_result['operations'])}"
    )

    st.caption(
        f"Total changes: {last_result['count']:,}"
    )


# ==================================================
# Cleaned Dataset
# ==================================================

st.divider()
st.subheader("Cleaned Dataset")

cleaned_df = st.session_state["working_df"]

st.dataframe(
    cleaned_df.head(20),
    use_container_width=True,
)


# ==================================================
# Excel Export
# ==================================================

@st.cache_data(show_spinner=False)
def export_cleaned_dataset(df):

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            index=False,
            sheet_name="Cleaned Data"
        )

    return excel_buffer.getvalue()


cleaned_df = st.session_state["working_df"]

if st.session_state["cleaning_revision"] > 0:

    excel_bytes = export_cleaned_dataset(cleaned_df)

    st.download_button(
        label="Download Cleaned Dataset (.xlsx)",
        data=excel_bytes,
        file_name="cleaned_data.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
        key="download_cleaned_dataset",
        on_click="ignore",
    )

else:

    st.download_button(
        label="Download Cleaned Dataset (.xlsx)",
        data=b"",
        file_name="cleaned_data.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
        key="download_cleaned_dataset",
        disabled=True,
    )