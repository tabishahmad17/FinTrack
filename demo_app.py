import streamlit as st

from app import main

st.set_page_config(
    page_title="FinTrack",
    page_icon="💰",
    layout="wide"
)

if "mode" not in st.session_state:
    st.session_state.mode = "home"


if st.session_state.mode == "home":

    st.title("FinTrack")
    st.caption("Personal Expense & Budget Management System")

    left, right = st.columns(2)

    with left:

        st.subheader("📊 Explore Demo")

        st.write(
            "Explore dashboards and analytics using sample data."
        )

        if st.button("Explore Demo"):
            st.session_state.mode = "demo"
            st.rerun()

    with right:

        st.subheader("🔐 Personal Workspace")

        st.write(
            "Manage your real expenses with permanent MySQL storage."
        )

        if st.button("Personal Workspace"):
            st.session_state.mode = "personal"
            st.rerun()


elif st.session_state.mode == "demo":

    main(demo=True, configure_page=False)

    if st.sidebar.button("Back to Home"):
        st.session_state.mode = "home"
        st.rerun()


elif st.session_state.mode == "personal":

    from frontend.auth_page import (
        auth_page,
        end_api_session
    )

    auth_page()

    if st.button("Back to Home"):

        if end_api_session():

            st.session_state.mode = "home"

            st.rerun()