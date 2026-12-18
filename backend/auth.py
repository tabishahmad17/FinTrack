from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
import mysql.connector

from email_validator import validate_email, EmailNotValidError
from backend.workspace_database import get_workspace_connection


hasher = PasswordHasher()


def hash_password(password):

    return hasher.hash(password)


def verify_password(password, password_hash):

    try:
        return hasher.verify(password_hash, password)

    except (VerificationError, InvalidHashError):
        return False

DUMMY_PASSWORD_HASH = hash_password("FinTrackDummyPassword123")

def register_user(email, password):

    try:
        email = validate_email(
            email.strip(),
            check_deliverability=False
        ).normalized.lower()

    except EmailNotValidError:
        raise ValueError("Enter a valid email address")

    password_length = len(password)

    if password_length < 10 or password_length > 128:

        raise ValueError(
           f"Password contains {password_length} characters. "
          "Minimum 10 and maximum 128 required."
    )
    password_hash = hash_password(password)

    connection = None
    cursor = None


    try:

        connection = get_workspace_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO users (email, password_hash)
            VALUES (%s, %s)
        """

        values = (email, password_hash)

        cursor.execute(query, values)

        user_id = cursor.lastrowid

        connection.commit()

        return user_id

    except mysql.connector.IntegrityError as e:

        if connection is not None:
            connection.rollback()

        if e.errno == 1062:
            raise ValueError(
                "Unable to register. Try signing in."
            )

        raise

    except mysql.connector.Error:

        if connection is not None:
            connection.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()

def login_user(email, password):

    try:
        email = validate_email(
            email.strip(),
            check_deliverability=False
        ).normalized.lower()

    except EmailNotValidError:
        return None

    if not 10 <= len(password) <= 128:
        return None

    connection = None
    cursor = None

    try:

        connection = get_workspace_connection()

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT user_id, email, password_hash
            FROM users
            WHERE email = %s
        """

        cursor.execute(query, (email,))

        user = cursor.fetchone()

        if user is None:
            verify_password(password, DUMMY_PASSWORD_HASH)
            return None

        if not verify_password(
            password,
            user["password_hash"]
        ):
            return None

        return {
            "user_id": user["user_id"],
            "email": user["email"]
        }

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()