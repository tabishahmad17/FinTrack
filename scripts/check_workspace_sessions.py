import secrets

from backend.workspace_sessions import (
    create_session,
    get_session_user,
    revoke_session
)


def main():

    user_id = int(input("Enter existing user ID: "))

    token = create_session(user_id)

    try:

        print("Token generated successfully")

        user = get_session_user(token)

        assert user is not None
        assert user["user_id"] == user_id

        print("User verified successfully")

        invalid_token = secrets.token_urlsafe(32)

        assert get_session_user(invalid_token) is None

        print("Invalid token rejected successfully")

    finally:

        revoke_session(token)

    assert get_session_user(token) is None

    print("Session revoked successfully")

    print("\nAll session tests passed")


if __name__ == "__main__":
    main()