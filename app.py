
import streamlit as st
from io import BytesIO
import pandas as pd
import hashlib
import base64
from pathlib import Path

from utils.style import apply_global_styles


st.set_page_config(
    page_title="Home | Data Detective",
    page_icon="assets/data_detective_icon.svg",
    layout="wide",
    initial_sidebar_state="collapsed"
)

apply_global_styles()

st.logo(
    "assets/data_detective_logo.svg",
    icon_image="assets/data_detective_icon.svg",
    size="large"
)


@st.cache_data(show_spinner=False)
def load_dataset(file_data, file_name):

    if file_name.lower().endswith(".csv"):
        try:
            df = pd.read_csv(
                BytesIO(file_data),
                encoding="utf-8-sig"
            )
        except UnicodeDecodeError:
            df = pd.read_csv(
                BytesIO(file_data),
                encoding="cp1256"
            )
    else:
        sheets = pd.read_excel(BytesIO(file_data), sheet_name=None)
        first_name = next(iter(sheets))
        df = sheets[first_name]
        st.session_state["excel_sheets"] = sheets
        st.session_state["active_sheet_name"] = first_name

    return df


def home_page():

    logo_path = Path(__file__).parent / "assets" / "homelogo.svg"

    st.markdown("""
    <style>

        .home-tagline {
            text-align: center;
            color: #64816A;
            font-size: 14px;
            margin: 15px 0 25px;
            font-weight: 600;
        }

        .section-title {
            color: #245C38;
            font-size: 21px;
            font-weight: 700;
            margin-bottom: 5px;
            text-align: center;
        }

        .section-description {
            color: #718274;
            font-size: 14px;
            margin-bottom: 18px;
            text-align: center;
        }

        .upload-status-success {
            margin: 18px 0;
            padding: 14px 18px;
            border-radius: 10px;
            background: #E2F4E7;
            border: 1px solid #8BC79A;
            color: #14532D;
            font-size: 1.15rem;
            font-weight: 800;
            text-align: center;
        }

        .current-file-status {
            margin: 12px 0;
            padding: 10px 14px;
            border-left: 4px solid #217346;
            background: #EAF3EA;
            color: #17452A;
            font-size: 1.02rem;
            font-weight: 650;
            border-radius: 6px;
        }

        div[data-testid="stAlert"] {
            text-align: center;
        }

        div[data-testid="stPageLink"] {
            height: 100%;
        }

        div[data-testid="stPageLink"] a {
            background: #FFFFFF;
            border: 1px solid #DCEBDD;
            border-radius: 12px;
            padding: 25px 20px;
            min-height: 165px;
            height: 100%;
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            justify-content: center;
            gap: 15px;
            text-decoration: none;
            transition: all 0.2s ease;
        }

        div[data-testid="stPageLink"] a:hover {
            border-color: #217346;
            background: #F0F7F0;
            transform: translateY(-3px);
        }

        div[data-testid="stPageLink"] a p {
            color: #217346;
            font-size: 19px;
            font-weight: 700;
        }

        div[data-testid="stPageLink"] a span {
            color: #217346;
        }

        section[data-testid="stSidebar"] {
            background-color: #EAF3EA;
        }

        [data-testid="stSidebarHeader"] {
            background-color: #EAF3EA;
        }

    </style>
    """, unsafe_allow_html=True)

    # Home Hero

    if not logo_path.exists():
        st.error("Home logo file not found.")

    else:
        logo_data = base64.b64encode(
            logo_path.read_bytes()
        ).decode("ascii")

        st.html(f"""
        <div style="
            width: 100%;
            box-sizing: border-box;
            padding: 45px 10px 20px;
            display: flex;
            justify-content: center;
            align-items: center;
        ">
            <div style="
                width: 100%;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                text-align: center;
                gap: 10px;
            ">

                <img
                    src="data:image/svg+xml;base64,{logo_data}"
                    alt="Data Detective Logo"
                    style="
                        display: block;
                        width: 105px;
                        height: 105px;
                        object-fit: contain;
                        pointer-events: none;
                        user-select: none;
                    "
                >

                <div style="
                    color: #217346;
                    font-size: 58px;
                    font-weight: 850;
                    letter-spacing: -1.5px;
                    line-height: 1.15;
                    text-align: center;
                ">
                    Data Detective
                </div>

                <div style="
                    color: #718274;
                    font-size: 19px;
                    text-align: center;
                ">
                    Your Personal Data Quality Platform
                </div>

            </div>
        </div>
        """)

    st.markdown("""
    <div class="home-tagline">
        PROFILE &nbsp; • &nbsp; DETECT &nbsp; • &nbsp;
        CLEAN &nbsp; • &nbsp; VALIDATE &nbsp; • &nbsp; REPORT
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Dataset Upload

    left, center, right = st.columns([1, 3, 1])

    with center:

        st.markdown(
            '<div class="section-title">Welcome!</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-description">'
            'Upload your dataset to explore your data '
            'and discover potential quality issues.'
            '</div>',
            unsafe_allow_html=True
        )

        uploaded_file = st.file_uploader(
            "Choose your dataset",
            type=["csv", "xlsx"],
            help="Supported formats: CSV and Excel (.xlsx)"
        )

        st.caption(
            "Excel (.xlsx)  |  CSV (.csv)"
        )

    if uploaded_file is not None:

        try:
            file_data = uploaded_file.getvalue()

            current_file_hash = hashlib.md5(
                file_data
            ).hexdigest()

            previous_file_hash = st.session_state.get(
                "file_hash"
            )

            if current_file_hash != previous_file_hash:

                keys_to_clear = [
                    "cleaned_df",
                    "cleaning_log",
                    "working_df",
                    "working_source_token",
                    "cleaning_history",
                    "cleaning_future",
                    "cleaning_status",
                    "cleaning_result_committed",
                    "cleaning_preview",
                    "excel_sheets",
                    "active_sheet_name",
                    "dataset_info",
                    "validation_rules",
                    "validation_results"
                ]

                for key in keys_to_clear:
                    st.session_state.pop(key, None)

                st.session_state["file_hash"] = current_file_hash

            with st.spinner("Uploading and reading your dataset..."):
                df = load_dataset(
                    file_data,
                    uploaded_file.name
                )

            if df.empty:
                st.error("The uploaded dataset is empty.")
                st.stop()

            if len(df.columns) == 0:
                st.error("No columns found.")
                st.stop()

            if df.columns.isna().any() or any(
                str(column).strip() == "" for column in df.columns
            ):
                st.error("Invalid column names found.")
                st.stop()

            st.session_state["df"] = df
            st.session_state["file_name"] = uploaded_file.name
            st.session_state["dataset_info"] = {
                "file_name": uploaded_file.name,
                "file_size_bytes": len(file_data),
                "loaded_at": pd.Timestamp.now().isoformat(),
            }

            st.markdown("""
            <div class="upload-status-success">
                ✓ Dataset uploaded successfully!
            </div>
            """, unsafe_allow_html=True)

        except Exception as error:
            st.error(
                f"Unable to process the dataset: {error}"
            )

    # Current File Name

    if "df" in st.session_state:

        st.markdown(
            f"<div class='current-file-status'>📄 Current file: "
            f"<strong>{st.session_state['file_name']}</strong></div>",
            unsafe_allow_html=True
        )

    else:

        st.info(
            "Your dataset will appear here after uploading."
        )

    st.divider()

    # Explore Data Detective

    st.markdown(
        """
        <div style="text-align: center; margin-bottom: 20px;">
            <h3 style="color: #245C38;">
                Explore Data Detective
            </h3>
            <p style="color: #718274; font-size: 14px;">
                Choose a section to explore your dataset and manage its quality.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.page_link(
            "pages/1_Data_Overview.py",
            label="Data Overview",
            icon=":material/analytics:",
            help="Explore statistics, summaries and visualizations.",
            use_container_width=True
        )

    with col2:

        st.page_link(
            "pages/2_Issue_Detection.py",
            label="Issue Detection",
            icon=":material/search:",
            help="Discover missing values, duplicates and inconsistencies.",
            use_container_width=True
        )

    with col3:

        st.page_link(
            "pages/3_Data_Cleaning.py",
            label="Data Cleaning",
            icon=":material/cleaning_services:",
            help="Clean your dataset and compare the results.",
            use_container_width=True
        )

    st.write("")

    col1, col2 = st.columns(2)

    with col1:

        st.page_link(
            "pages/4_Validation.py",
            label="Data Validation",
            icon=":material/verified:",
            help="Create validation rules and check data accuracy.",
            use_container_width=True
        )

    with col2:

        st.page_link(
            "pages/5_Reports.py",
            label="Reports & Exports",
            icon=":material/description:",
            help="Export datasets and generate quality reports.",
            use_container_width=True
        )


# Navigation

home_page_object = st.Page(
    home_page,
    title="Home",
    icon=":material/home:",
    default=True
)

st.session_state["home_page_object"] = home_page_object

pages = [
    home_page_object,

    st.Page(
        "pages/1_Data_Overview.py",
        title="Data Overview",
        icon=":material/analytics:"
    ),

    st.Page(
        "pages/2_Issue_Detection.py",
        title="Issue Detection",
        icon=":material/search:"
    ),

    st.Page(
        "pages/3_Data_Cleaning.py",
        title="Data Cleaning",
        icon=":material/cleaning_services:"
    ),

    st.Page(
        "pages/4_Validation.py",
        title="Validation",
        icon=":material/verified:"
    ),

    st.Page(
        "pages/5_Reports.py",
        title="Reports",
        icon=":material/description:"
    )
]

navigation = st.navigation(pages)
navigation.run()
