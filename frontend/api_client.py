import os
import requests


API_BASE_URL = os.getenv(
    "FINTRACK_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


class APIError(Exception):

    def __init__(self, message, status_code=None):

        super().__init__(message)

        self.status_code = status_code


def api_request(method, endpoint, token=None, payload=None):

    headers = {}

    if token:

        headers["Authorization"] = f"Bearer {token}"

    try:

        response = requests.request(
            method=method,
            url=f"{API_BASE_URL}{endpoint}",
            headers=headers,
            json=payload,
            timeout=(5,60),
            allow_redirects=False
        )

    except requests.Timeout:

       raise APIError(
        "Server response timed out. Please try again."
    ) from None

    except requests.RequestException:

       raise APIError(
        "Unable to connect to FinTrack API"
    )       from None

    except requests.RequestException:

        raise APIError(
            "Unable to connect to FinTrack API"
        ) from None

    try:

        data = response.json()

    except ValueError:

        raise APIError(
            "Invalid response from API",
            response.status_code
        ) from None

    if not 200 <= response.status_code < 300:

        message = (
            data.get("detail", "API request failed")
            if isinstance(data, dict)
            else "API request failed"
        )

        raise APIError(
            str(message),
            response.status_code
        )

    return data


def api_send_code(email):

    return api_request(
        "POST",
        "/auth/send-code",
        payload={"email": email}
    )


def api_register(email, password, otp):

    return api_request(
        "POST",
        "/auth/register",
        payload={
            "email": email,
            "password": password,
            "otp": otp
        }
    )
def api_login(email, password):

    return api_request(
        "POST",
        "/auth/login",
        payload={
            "email": email,
            "password": password
        }
    )

def api_get_user(token):

    return api_request(
        "GET",
        "/auth/me",
        token=token
    )


def api_logout(token):

    return api_request(
        "POST",
        "/auth/logout",
        token=token
    )