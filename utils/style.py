
import streamlit as st
import requests


def _sync_background_cleaning():
    """Collect completed cleaning work on the next Streamlit rerun, on any page."""
    future = st.session_state.get("cleaning_future")

    if future is None or not future.done():
        return

    if st.session_state.get("cleaning_result_committed", False):
        return

    try:
        result_df, log_rows, operation = future.result()

        st.session_state["working_df"] = result_df
        st.session_state.setdefault("cleaning_history", []).extend(log_rows)
        st.session_state["last_cleaning_operation"] = operation
        st.session_state["cleaning_status"] = "completed"
        st.session_state["cleaning_result_committed"] = True

    except Exception as exc:
        st.session_state["cleaning_status"] = "failed"
        st.session_state["cleaning_error"] = str(exc)
        st.session_state["cleaning_result_committed"] = True


def apply_global_styles():

    _sync_background_cleaning()

    st.markdown("""
    <style>
        /* Main application - Green Spreadsheet Background */
        .stApp {
            background-color: #EAF3E8;
            background-image:
                linear-gradient(rgba(33, 115, 70, 0.09) 1px, transparent 1px),
                linear-gradient(90deg, rgba(33, 115, 70, 0.09) 1px, transparent 1px);
            background-size: 36px 36px;
            color: #26382B;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }

        /* Headings */
        h1, h2, h3 {
            color: #245C38;
            font-weight: 700;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background-color: #EAF3EA;
            border-right: 1px solid #D6E8D8;
        }

        section[data-testid="stSidebar"] * {
            color: #26382B;
        }

        /* Buttons */
        .stButton > button {
            background-color: #217346;
            color: white;
            border: none;
            border-radius: 8px;
            font-weight: 600;
            padding: 10px 18px;
            min-height: 42px;
            overflow: visible;
            line-height: 1.4;
        }

        .stButton > button:hover {
            background-color: #185C37;
            color: white;
        }

        /* Prevent button content clipping */
        .stButton {
            overflow: visible !important;
        }

        /* Metrics */
        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #DCEBDD;
            padding: 18px;
            border-radius: 12px;
        }

        div[data-testid="stMetricValue"] {
            color: #217346;
        }

        /* Dataframes */
        div[data-testid="stDataFrame"] {
            border: 1px solid #DCEBDD;
            border-radius: 10px;
        }

        /* Inputs */
        .stTextInput input,
        .stNumberInput input,
        .stTextArea textarea {
            border-radius: 8px;
        }

        /* File uploader */
        [data-testid="stFileUploader"] {
            background-color: #FFFFFF;
            border: 1px dashed #91BD9A;
            border-radius: 12px;
            padding: 16px;
        }

        /* Home button visibility fix */
        div[data-testid="stButton"] {
            overflow: visible !important;
            padding-top: 4px !important;
        }

        div[data-testid="stButton"] button {
            min-height: 44px !important;
            height: auto !important;
            line-height: 1.5 !important;
            overflow: visible !important;
            white-space: normal !important;
        }
    </style>
    """, unsafe_allow_html=True)

    # Bug report form
    with st.sidebar.popover("Report a problem", use_container_width=True):
        st.markdown("**Found a bug or something not working?**")

        with st.form("bug_report_form", clear_on_submit=True):
            reporter = st.text_input("Your name (optional)")
            reply_email = st.text_input("Email (optional)")
            details = st.text_area(
                "Describe the problem",
                placeholder="What happened? What did you expect?"
            )

            submitted = st.form_submit_button(
                "Send report",
                use_container_width=True
            )

        if submitted:
            try:
                endpoint = st.secrets.get("FORMSPREE_ENDPOINT", "")
            except Exception:
                endpoint = ""

            if not endpoint:
                st.error(
                    "Bug reporting is not configured yet. "
                    "Add FORMSPREE_ENDPOINT to Streamlit secrets."
                )

            elif not details.strip():
                st.warning("Please describe the problem before sending.")

            else:
                try:
                    response = requests.post(
                        endpoint,
                        data={
                            "name": reporter,
                            "email": reply_email,
                            "message": details,
                            "application": "Data Detective"
                        },
                        timeout=15
                    )

                    response.raise_for_status()
                    st.success("Thank you! Your report has been sent.")

                except requests.RequestException:
                    st.error(
                        "The report could not be sent. Please try again later."
                    )

    # Privacy & Data Security
    with st.sidebar.popover("Privacy & Data Security", use_container_width=True):
        st.subheader("Privacy & Data Security")

        st.markdown("""
        **Your data matters. Your privacy is important to us.**

        Data Detective respects your privacy and is designed to keep your data secure.

        - **No Permanent Storage:** Uploaded datasets are not intentionally saved in a permanent database.
        - **Temporary Processing:** Your data is processed during your active application session.
        - **No Data Sharing:** Your uploaded datasets are not intentionally shared with third parties.
        - **User Control:** You can download your cleaned datasets and reports directly.
        - **Session-Based Data:** Data stored in the application's session is temporary and is not intended to be retained after your session ends.

        By using Data Detective, you remain in control of your datasets.
        """)

    # Feedback
    with st.sidebar.popover("Feedback", use_container_width=True):
        st.subheader("Share Your Feedback")

        st.markdown("Have an idea or suggestion to improve Data Detective?")

        with st.form("feedback_form", clear_on_submit=True):
            feedback_name = st.text_input("Your name (optional)")
            feedback_email = st.text_input("Email (optional)")

            feedback_type = st.selectbox(
                "Feedback type",
                [
                    "Suggestion",
                    "Feature Request",
                    "General Feedback"
                ]
            )

            feedback_message = st.text_area(
                "Your feedback",
                placeholder="Share your thoughts..."
            )

            feedback_submitted = st.form_submit_button(
                "Send feedback",
                use_container_width=True
            )

        if feedback_submitted:
            try:
                endpoint = st.secrets.get("FORMSPREE_ENDPOINT", "")
            except Exception:
                endpoint = ""

            if not endpoint:
                st.error(
                    "Feedback is not configured yet. "
                    "Add FORMSPREE_ENDPOINT to Streamlit secrets."
                )

            elif not feedback_message.strip():
                st.warning("Please enter your feedback before sending.")

            else:
                try:
                    response = requests.post(
                        endpoint,
                        data={
                            "name": feedback_name,
                            "email": feedback_email,
                            "feedback_type": feedback_type,
                            "message": feedback_message,
                            "application": "Data Detective"
                        },
                        timeout=15
                    )

                    response.raise_for_status()
                    st.success("Thank you for your feedback!")

                except requests.RequestException:
                    st.error(
                        "Your feedback could not be sent. Please try again later."
                    )

    # About Developer
    with st.sidebar.popover("About Developer", use_container_width=True):
        st.subheader("About the Developer")

        st.markdown("### Mohamed Ahmed Medany")

        st.markdown("""
        Developer of **Data Detective**.

        Connect with me:
        """)

        st.markdown(
            "[LinkedIn](https://www.linkedin.com/in/-mohamed-medany/)"
        )

        st.markdown(
            "[GitHub](https://github.com/VAKRIX)"
        )

        st.markdown("---")

        st.markdown("""
        **Proprietary Software**

        © 2026 Mohamed Ahmed Medany. All Rights Reserved.

        Data Detective is proprietary software. Its source code,
        original design, and materials may not be copied,
        modified, or redistributed without prior written permission,
        except where permitted by applicable law.
        """)

    # Version & Credits
    with st.sidebar.popover("Version & Credits", use_container_width=True):
        st.subheader("Version Information")

        st.markdown("""
        **Application:** Data Detective

        **Version:** 1.00

        **Built with:**
        - Python
        - Streamlit
        - Pandas
        - Plotly
        - Pandera
        """)
    