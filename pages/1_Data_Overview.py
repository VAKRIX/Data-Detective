
import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

from engines.profiler import profile_dataset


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


st.title("Dataset Overview")
st.caption("Explore your dataset and understand its structure.")


if "df" not in st.session_state:
    st.warning("Please upload a dataset from the Home page.")
    st.stop()


df = st.session_state["df"]


@st.cache_data(show_spinner="Profiling your dataset...")
def get_dataset_profile(df, date_format):
    return profile_dataset(df, date_format, version=2)


# Initial profiling
profile, column_profile, numeric_profile, categorical_profile, _ = (
    get_dataset_profile(df, "US")
)


# Dataset Summary
st.subheader("Dataset Summary")

dataset_info = st.session_state.get("dataset_info", {})

file_size = dataset_info.get("file_size_bytes", 0) / (1024 * 1024)
memory_size = profile["memory_usage"] / 1024
missing_values = int(df.isnull().sum().sum())

col1, col2, col3 = st.columns(3)

col1.metric("Total Columns", f"{profile['total_columns']:,}")
col2.metric("Total Rows", f"{profile['total_rows']:,}")
col3.metric("Duplicate Rows", f"{profile['duplicate_rows']:,}")

col4, col5, col6 = st.columns(3)

col4.metric("Missing Values", f"{missing_values:,}")
col5.metric("File Size", f"{file_size:.2f} MB")
col6.metric("Memory Usage", f"{memory_size:.2f} MB")

st.divider()


# Data Preview
st.subheader("Data Preview")

st.dataframe(
    df.head(10),
    use_container_width=True
)

st.divider()


# Column Profile
st.subheader("Column Profile")

st.dataframe(
    column_profile,
    use_container_width=True,
    hide_index=True
)

st.divider()


# Numeric Statistics
st.subheader("Numeric Statistics")

if numeric_profile.empty:
    st.info("No numeric columns found in this dataset.")

else:
    st.dataframe(
        numeric_profile,
        use_container_width=True,
        hide_index=True
    )

    # IQR & Outlier Analysis
    st.subheader("IQR & Outlier Analysis")

    iqr_profile = numeric_profile[[
        "Column",
        "Q1",
        "Q3",
        "IQR",
        "Lower Bound",
        "Upper Bound",
        "Outlier Count",
        "Outlier %",
        "Outlier Values"
    ]].copy()

    st.dataframe(
        iqr_profile,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Outliers are identified using the 1.5 × IQR method. "
        "No values are removed or modified."
    )

    # Data Visualization
    st.divider()
    st.subheader("Data Visualization")

    numeric_columns = df.select_dtypes(include="number").columns.tolist()

    if not numeric_columns:
        st.info("No numeric columns available for visualization.")

    else:
        selected_column = st.selectbox(
            "Select Numeric Column",
            options=numeric_columns
        )

        selected_data = df[selected_column].dropna()

        if selected_data.empty:
            st.warning("This column has no valid numeric values.")

        else:
            # Histogram
            st.markdown("#### Distribution Histogram")

            bins = st.slider(
                "Number of Bins",
                min_value=5,
                max_value=100,
                value=30,
                step=5
            )

            histogram = px.histogram(
                x=selected_data,
                nbins=bins,
                labels={
                    "x": selected_column,
                    "count": "Frequency"
                },
                title=f"Distribution of {selected_column}"
            )

            histogram.update_layout(
                xaxis_title=selected_column,
                yaxis_title="Frequency",
                bargap=0.05
            )

            st.plotly_chart(
                histogram,
                use_container_width=True
            )

            # Box Plot
            st.markdown("#### Box Plot")

            box_plot = px.box(
                y=selected_data,
                points="outliers",
                labels={
                    "y": selected_column
                },
                title=f"Box Plot of {selected_column}"
            )

            box_plot.update_layout(
                yaxis_title=selected_column
            )

            st.plotly_chart(
                box_plot,
                use_container_width=True
            )

            # Correlation Heatmap
            st.markdown("#### Correlation Heatmap")

            if len(numeric_columns) < 2:
                st.info(
                    "At least two numeric columns are required "
                    "for correlation analysis."
                )

            else:
                selected_corr_columns = st.multiselect(
                    "Select Columns for Correlation",
                    options=numeric_columns,
                    default=numeric_columns
                )

                if len(selected_corr_columns) < 2:
                    st.info("Select at least two columns.")

                else:
                    correlation = df[selected_corr_columns].corr(
                        method="pearson"
                    )

                    heatmap = px.imshow(
                        correlation,
                        text_auto=".2f",
                        color_continuous_scale="RdBu_r",
                        zmin=-1,
                        zmax=1,
                        aspect="auto",
                        title="Pearson Correlation Matrix"
                    )

                    heatmap.update_layout(
                        xaxis_title="Columns",
                        yaxis_title="Columns"
                    )

                    st.plotly_chart(
                        heatmap,
                        use_container_width=True
                    )

                    st.caption(
                        "Correlation ranges from -1 to +1. "
                        "Positive values indicate positive relationships, "
                        "while negative values indicate inverse relationships. "
                        "Correlation does not imply causation."
                    )


# Categorical Data Visualization
st.divider()
st.subheader("Categorical Data Visualization")

categorical_columns = df.select_dtypes(
    include=["object", "category", "string"]
).columns.tolist()

if not categorical_columns:
    st.info("No categorical columns available for visualization.")

else:
    selected_cat_column = st.selectbox(
        "Select Categorical Column",
        options=categorical_columns,
        key="categorical_visualization_column"
    )

    top_n = st.slider(
        "Number of Categories to Display",
        min_value=5,
        max_value=50,
        value=10,
        step=5,
        key="categorical_top_n"
    )

    category_counts = (
        df[selected_cat_column]
        .dropna()
        .value_counts()
        .head(top_n)
        .reset_index()
    )

    category_counts.columns = ["Category", "Frequency"]

    if category_counts.empty:
        st.warning("This column has no valid categorical values.")

    else:
        category_counts["Percentage"] = (
            category_counts["Frequency"]
            / df[selected_cat_column].count()
            * 100
        ).round(2)

        st.markdown("#### Category Distribution")

        category_chart = px.bar(
            category_counts,
            x="Category",
            y="Frequency",
            text="Frequency",
            title=f"Top {top_n} Categories in {selected_cat_column}",
            hover_data=["Percentage"]
        )

        category_chart.update_layout(
            xaxis_title="Category",
            yaxis_title="Frequency",
            xaxis_tickangle=-45
        )

        st.plotly_chart(
            category_chart,
            use_container_width=True
        )

        st.markdown("#### Category Statistics")

        st.dataframe(
            category_counts,
            use_container_width=True,
            hide_index=True
        )


st.divider()


# Categorical Statistics
st.subheader("Categorical Statistics")

if categorical_profile.empty:
    st.info("No categorical columns found in this dataset.")

else:
    st.dataframe(
        categorical_profile,
        use_container_width=True,
        hide_index=True
    )

st.divider()


# Datetime Statistics
st.subheader("Datetime Statistics")

date_format = st.selectbox(
    "Date Format",
    options=["US", "UK"],
    format_func=lambda x: (
        "US (MM/DD/YYYY)" if x == "US"
        else "UK (DD/MM/YYYY)"
    ),
    help="Choose how ambiguous text dates should be interpreted."
)

datetime_profile = get_dataset_profile(df, date_format)[4]

if datetime_profile.empty:
    st.info("No datetime columns found in this dataset.")

else:
    st.dataframe(
        datetime_profile,
        use_container_width=True,
        hide_index=True
    )

st.divider()


# Excel Report Export
st.subheader("Export Dataset Overview")


def create_excel_report():

    output = BytesIO()

    summary_data = pd.DataFrame({
        "Metric": [
            "Total Rows",
            "Total Columns",
            "Duplicate Rows",
            "Missing Values",
            "File Size (MB)",
            "Memory Usage (MB)"
        ],
        "Value": [
            profile["total_rows"],
            profile["total_columns"],
            profile["duplicate_rows"],
            missing_values,
            round(file_size, 2),
            round(memory_size, 2)
        ]
    })

    numeric_export = numeric_profile.copy()

    if "Outlier Values" in numeric_export.columns:
        numeric_export["Outlier Values"] = (
            numeric_export["Outlier Values"].apply(
                lambda values: ", ".join(map(str, values))
            )
        )

    with pd.ExcelWriter(output, engine="openpyxl") as writer:

        summary_data.to_excel(
            writer,
            sheet_name="Dataset Summary",
            index=False
        )

        column_profile.to_excel(
            writer,
            sheet_name="Column Profile",
            index=False
        )

        numeric_export.to_excel(
            writer,
            sheet_name="Numeric Statistics",
            index=False
        )

        categorical_profile.to_excel(
            writer,
            sheet_name="Categorical Statistics",
            index=False
        )

        datetime_profile.to_excel(
            writer,
            sheet_name="Datetime Statistics",
            index=False
        )

    output.seek(0)

    return output.getvalue()


excel_data = create_excel_report()

st.download_button(
    label="Download Excel Report",
    data=excel_data,
    file_name="Data_Detective_Overview.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    icon=":material/download:"
)
