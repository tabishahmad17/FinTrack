import time
import hashlib

from email_validator import (
    validate_email,
    EmailNotValidError
)

from backend.workspace_expenses import (
    execute_read,
    execute_write
)

def consume_attempt(scope, limit, window_seconds=60):

    window_start = (
        int(time.time()) // window_seconds
    ) * window_seconds

    bucket_key = hashlib.sha256(
        scope.encode("utf-8")
    ).digest()

    query = """
        INSERT INTO auth_rate_limits
        (bucket_key, window_start, attempts)

        VALUES (%s, %s, 1)

        ON DUPLICATE KEY UPDATE
            attempts = LEAST(attempts + 1, %s)
    """

    execute_write(
        query,
        (bucket_key, window_start, limit + 1)
    )

    results = execute_read(
        """
        SELECT attempts
        FROM auth_rate_limits
        WHERE bucket_key = %s
        AND window_start = %s
        """,
        (bucket_key, window_start)
    )

    return bool(results) and results[0]["attempts"] <= limit


def allow_auth_attempt(action, email):

    try:

        email = validate_email(
            email.strip(),
            check_deliverability=False
        ).normalized.lower()

    except EmailNotValidError:

        email = email.strip().lower()

    if action == "login":

        global_limit = 60
        email_limit = 5

    elif action == "register":

        global_limit = 10
        email_limit = 3

    else:

        raise ValueError("Invalid authentication action")

    if not consume_attempt(
        f"{action}:global",
        global_limit
    ):

        return False

    return consume_attempt(
        f"{action}:{email}",
        email_limit
    )

def allow_code_request(email):

    if not consume_attempt("otp:global:minute", 10):
        return False

    if not consume_attempt(f"otp:{email}:minute", 1):
        return False

    if not consume_attempt(f"otp:{email}:hour", 5, 3600):
        return False

    return consume_attempt("otp:global:day", 100, 86400)