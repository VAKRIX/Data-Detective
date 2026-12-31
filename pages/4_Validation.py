
import streamlit as st
import pandas as pd
from engines.validator import validate_dataset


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


@st.cache_data(show_spinner=False)
def run_validation(df, rules):
    return validate_dataset(df, rules)


# Page Header

st.title("Data Validation")

st.caption(
    "Create validation rules and check your dataset "
    "to ensure data accuracy and consistency."
)


if "df" not in st.session_state:
    st.warning("Please upload a dataset from the Home page.")
    st.stop()


df = st.session_state["df"]

if df.empty or len(df.columns) == 0:
    st.warning("The uploaded dataset has no data or columns to validate.")
    st.stop()


# Create Validation Rule

st.subheader("Create Validation Rule")

st.caption(
    "Define conditions that your dataset must satisfy."
)


with st.container(border=True):

    column = st.selectbox(
        "Select Column",
        options=df.columns.tolist()
    )

    rule_type = st.selectbox(
        "Select Rule Type",
        options=[
            "Data Types",
            "Required",
            "Unique",
            "Numeric Range",
            "Allowed Values",
            "Email Format"
        ]
    )

    if rule_type == "Data Types":

        expected_type = st.selectbox(
            "Expected Data Type",
            options=["Integer", "Float", "String", "Date"]
        )

    if rule_type == "Numeric Range":

        col1, col2 = st.columns(2)

        with col1:
            min_value = st.number_input(
                "Minimum Value",
                value=0.0
            )

        with col2:
            max_value = st.number_input(
                "Maximum Value",
                value=100.0
            )

    elif rule_type == "Allowed Values":

        allowed_values = st.text_area(
            "Allowed Values",
            placeholder="Enter values separated by commas"
        )

    if st.button(
        "Add Rule",
        type="primary",
        use_container_width=True
    ):

        rule = {
            "column": column,
            "type": rule_type
        }

        if rule_type == "Data Types":
            rule["expected_type"] = expected_type

        if rule_type == "Numeric Range":

            if min_value > max_value:
                st.error(
                    "Minimum value cannot exceed maximum value."
                )
                st.stop()

            rule["min"] = min_value
            rule["max"] = max_value

        elif rule_type == "Allowed Values":

            values = [
                value.strip()
                for value in allowed_values.split(",")
                if value.strip()
            ]

            if not values:
                st.error(
                    "Please enter at least one allowed value."
                )
                st.stop()

            rule["values"] = values

        # Run the new rule immediately

        with st.spinner("Checking validation rule..."):
            result = run_validation(df, [rule])

        if result.empty:
            st.error("Validation returned no results.")
            st.stop()

        rule["status"] = result.iloc[0]["Status"]
        rule["details"] = result.iloc[0]["Details"]
        rule["affected_rows"] = int(
            result.iloc[0]["Affected Rows"]
        )

        rules = st.session_state.get("validation_rules", [])
        rules.append(rule)

        st.session_state["validation_rules"] = rules

        # Previous results are no longer current
        st.session_state.pop("validation_results", None)

        st.success("Rule added and checked successfully!")


st.divider()


# Current Validation Rules

st.subheader("Current Validation Rules")

rules = st.session_state.get("validation_rules", [])


if rules:

    with st.container(border=True):

        display_rules = [
            {
                "Column": rule["column"],
                "Rule": rule["type"],
                "Status": rule["status"],
                "Affected Rows": rule.get("affected_rows", 0),
                "Details": rule["details"]
            }
            for rule in rules
        ]

        st.dataframe(
            display_rules,
            use_container_width=True,
            hide_index=True
        )

        # Remove Individual Rule

        st.subheader("Manage Rules")

        for index, rule in enumerate(rules):

            col1, col2 = st.columns([5, 1])

            with col1:
                st.write(
                    f"**{rule['column']}** — {rule['type']}"
                )

            with col2:
                if st.button(
                    "Remove",
                    key=f"remove_rule_{index}",
                    use_container_width=True
                ):

                    rules.pop(index)

                    st.session_state["validation_rules"] = rules
                    st.session_state.pop("validation_results", None)

                    st.rerun()

        st.divider()

        # Run All Validation Rules

        if st.button(
            "Run All Validation Rules",
            type="primary",
            use_container_width=True
        ):

            with st.spinner("Running all validation rules..."):

                results = run_validation(df, rules)

            if not results.empty:

                for index, result in results.iterrows():

                    rules[index]["status"] = result["Status"]
                    rules[index]["details"] = result["Details"]
                    rules[index]["affected_rows"] = int(
                        result["Affected Rows"]
                    )

                st.session_state["validation_rules"] = rules

                st.session_state["validation_results"] = (
                    results.to_dict("records")
                )

                st.success("Validation completed.")
                st.rerun()

            else:
                st.warning("No validation results were returned.")

        # Latest Validation Results

        if st.session_state.get("validation_results"):

            st.subheader("Latest Validation Results")

            results_df = pd.DataFrame(
                st.session_state["validation_results"]
            )

            total_rules = len(results_df)

            passed_rules = (
                results_df["Status"] == "Passed"
            ).sum()

            failed_rules = (
                results_df["Status"] == "Failed"
            ).sum()

            affected_rows = results_df["Affected Rows"].sum()

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Rules", total_rules)
            col2.metric("Passed", int(passed_rules))
            col3.metric("Failed", int(failed_rules))
            col4.metric("Affected Rows", int(affected_rows))

            st.dataframe(
                results_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                label="Download Validation Report",
                data=results_df.to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name="validation_report.csv",
                mime="text/csv",
                use_container_width=True
            )

        # Clear All Rules

        st.divider()

        if st.button(
            "Clear All Rules",
            use_container_width=True
        ):

            st.session_state["validation_rules"] = []
            st.session_state.pop("validation_results", None)

            st.rerun()


else:

    st.info(
        "No validation rules created yet. "
        "Create your first rule above to get started."
    )
