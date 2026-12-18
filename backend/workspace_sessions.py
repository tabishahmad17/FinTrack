import secrets
import hashlib

from backend.workspace_expenses import (
    execute_read,
    execute_write
)


def hash_token(token):

    return hashlib.sha256(
        token.encode("utf-8")
    ).digest()


def create_session(user_id):

    token = secrets.token_urlsafe(32)

    token_hash = hash_token(token)

    query = """
        INSERT INTO auth_sessions
        (token_hash, user_id, created_at, expires_at)

        VALUES (
            %s,
            %s,
            UTC_TIMESTAMP(),
            DATE_ADD(UTC_TIMESTAMP(), INTERVAL 8 HOUR)
        )
    """

    execute_write(query, (token_hash, user_id))

    return token


def get_session_user(token):

    if not isinstance(token, str) or len(token) != 43:
        return None

    token_hash = hash_token(token)

    query = """
        SELECT users.user_id, users.email

        FROM auth_sessions

        INNER JOIN users
            ON auth_sessions.user_id = users.user_id

        WHERE auth_sessions.token_hash = %s

        AND auth_sessions.expires_at > UTC_TIMESTAMP()
    """

    results = execute_read(query, (token_hash,))

    if not results:
        return None

    return results[0]


def revoke_session(token):

    token_hash = hash_token(token)

    query = """
        DELETE FROM auth_sessions
        WHERE token_hash = %s
    """

    return execute_write(query, (token_hash,))