import time
import streamlit as st

from app import main
from frontend.api_store import APIStore

from frontend.api_client import (
    api_send_code,
    api_register,
    api_login,
    api_get_user,
    api_logout,
    APIError
)


def clear_auth_state():

    st.session_state.pop("access_token", None)
    st.session_state.pop("authenticated_user", None)
    st.session_state.pop("notice", None)
    st.session_state.pop("otp_email", None)
    st.session_state.pop("last_auth_check", None)


def end_api_session():

    token = st.session_state.get("access_token")

    if token:

        try:

            api_logout(token)

        except APIError as e:

            if e.status_code != 401:

                st.error(
                    "Unable to end session. Please try again."
                )

                return False

    clear_auth_state()

    return True


def auth_page():

    if "auth_notice" in st.session_state:

        st.warning(
            st.session_state.pop("auth_notice")
        )

    token = st.session_state.get("access_token")

    if token:

        try:

            user = st.session_state.get("authenticated_user")

            last_check = st.session_state.get(
                "last_auth_check", 0
            )

            if user is None or time.monotonic() - last_check >= 60:

                user = api_get_user(token)

                st.session_state.authenticated_user = user

                st.session_state.last_auth_check = time.monotonic()

            st.sidebar.write(
                f"Logged in: {user['email']}"
            )

            if st.sidebar.button("Logout"):

                if end_api_session():

                    st.rerun()

                return

            store = APIStore(token)

            main(
                configure_page=False,
                store=store
            )

        except APIError as e:

            if e.status_code == 401:

                clear_auth_state()

                st.session_state["auth_notice"] = (
                    "Session expired. Please log in again."
                )

                st.rerun()

            else:

                st.error(str(e))

        return

    st.title("Personal Workspace")

    login_tab, register_tab = st.tabs(
        ["Login", "Create Account"]
    )

    # Login

    with login_tab:

        with st.form("login_form", clear_on_submit=True):

            email = st.text_input("Email")

            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button("Login")

        if submitted:

            try:

                result = api_login(email, password)

                st.session_state.pop("otp_email", None)

                st.session_state.access_token = (
                    result["access_token"]
                )

                st.session_state.authenticated_user = (
                    result["user"]
                )

                st.session_state.last_auth_check = time.monotonic()

                st.rerun()

            except APIError as e:

                st.error(str(e))

    # Registration and Email Verification

    with register_tab:

        with st.form("send_otp_form"):

            register_email = st.text_input(
                "Email",
                key="signup_email"
            )

            send_otp = st.form_submit_button("Send OTP")

        if send_otp:

            try:

                result = api_send_code(register_email)

                st.session_state["otp_email"] = (
                    register_email.strip()
                )

                st.info(result["message"])

            except APIError as e:

                st.error(str(e))

        otp_email = st.session_state.get("otp_email")

        if otp_email:

            st.caption(f"Registration for: {otp_email}")

            with st.form(
                "register_form",
                clear_on_submit=True
            ):

                otp = st.text_input(
                    "Enter 6-digit OTP",
                    max_chars=6,
                    type="password"
                )

                password = st.text_input(
                    "Password",
                    type="password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Create Account"
                )

            if submitted:

                if password != confirm_password:

                    st.error("Passwords do not match")

                else:

                    try:

                        api_register(
                            otp_email,
                            password,
                            otp
                        )

                        st.session_state.pop(
                            "otp_email", None
                        )

                        st.success(
                            "Account created successfully. Please log in."
                        )

                    except APIError as e:

                        st.error(str(e))