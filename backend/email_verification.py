import os
import secrets
import hashlib
import hmac

from dotenv import load_dotenv

from email_validator import (
    validate_email,
    EmailNotValidError
)

from backend.workspace_database import get_workspace_connection
from backend.workspace_expenses import execute_write

load_dotenv()


def normalize_email(email):

    try:

        return validate_email(
            email.strip(),
            check_deliverability=False
        ).normalized.lower()

    except EmailNotValidError:

        raise ValueError("Enter a valid email address")


def hash_code(email, code):

    secret = os.getenv("FINTRACK_OTP_SECRET")

    if not secret:

        raise RuntimeError("OTP secret not configured")

    return hmac.new(
        secret.encode("utf-8"),
        f"{email}:{code}".encode("utf-8"),
        hashlib.sha256
    ).digest()


def create_verification_code(email):

    email = normalize_email(email)

    code = f"{secrets.randbelow(1000000):06d}"

    code_hash = hash_code(email, code)

    query = """
        INSERT INTO email_verifications
        (
            email, token_hash, created_at,
            expires_at, failed_attempts
        )

        VALUES (
            %s, %s, UTC_TIMESTAMP(),
            DATE_ADD(UTC_TIMESTAMP(), INTERVAL 10 MINUTE),
            0
        )

        ON DUPLICATE KEY UPDATE
            token_hash = %s,
            created_at = UTC_TIMESTAMP(),
            expires_at = DATE_ADD(
                UTC_TIMESTAMP(), INTERVAL 10 MINUTE
            ),
            failed_attempts = 0
    """

    execute_write(
        query,
        (email, code_hash, code_hash)
    )

    return code


def verify_email_code(email, code):

    email = normalize_email(email)

    if not isinstance(code, str):
        return False

    if len(code) != 6 or not code.isascii() or not code.isdigit():
        return False

    supplied_hash = hash_code(email, code)

    connection = get_workspace_connection()
    cursor = None

    try:

        connection.start_transaction()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT token_hash
            FROM email_verifications
            WHERE email = %s
            AND expires_at > UTC_TIMESTAMP()
            AND failed_attempts < 5
            FOR UPDATE
            """,
            (email,)
        )

        row = cursor.fetchone()

        if row is None:

            connection.commit()

            return False

        valid = hmac.compare_digest(
            bytes(row["token_hash"]),
            supplied_hash
        )

        if valid:

            cursor.execute(
                """
                DELETE FROM email_verifications
                WHERE email = %s
                """,
                (email,)
            )

        else:

            cursor.execute(
                """
                UPDATE email_verifications
                SET failed_attempts = failed_attempts + 1
                WHERE email = %s
                """,
                (email,)
            )

        connection.commit()

        return valid

    except Exception:

        connection.rollback()
        raise

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()