import os
import requests

from dotenv import load_dotenv

load_dotenv()


def send_verification_email(email, code):

    api_key = os.getenv("BREVO_API_KEY")

    sender_email = os.getenv(
        "FINTRACK_SENDER_EMAIL"
    )

    if not api_key or not sender_email:

        raise RuntimeError(
            "Email service is not configured"
        )

    url = "https://api.brevo.com/v3/smtp/email"

    headers = {
        "api-key": api_key,
        "Content-Type": "application/json"
    }

    payload = {
        "sender": {
            "name": "FinTrack",
            "email": sender_email
        },

        "to": [
            {"email": email}
        ],

        "subject": "Verify your FinTrack account",

        "textContent": (
            f"Your FinTrack verification code is:\n\n"
            f"{code}\n\n"
            "This code expires in 10 minutes.\n"
            "Do not share this code with anyone."
        )
    }

    try:

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=10,
            allow_redirects=False
        )

    except requests.RequestException:

        raise RuntimeError(
            "Unable to connect to email service"
        ) from None

    if response.status_code != 201:

        raise RuntimeError(
            f"Email delivery request failed: "
            f"{response.status_code}"
        )