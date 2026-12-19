from backend.workspace_expenses import execute_write


def cleanup_expired_records():

    sessions = execute_write(
        """
        DELETE FROM auth_sessions
        WHERE expires_at <= UTC_TIMESTAMP()
        """,
        ()
    )

    otp_records = execute_write(
        """
        DELETE FROM email_verifications
        WHERE expires_at <= UTC_TIMESTAMP()
        """,
        ()
    )

    rate_limits = execute_write(
        """
        DELETE FROM auth_rate_limits
        WHERE window_start < UNIX_TIMESTAMP() - (7 * 86400)
        """,
        ()
    )

    return {
        "deleted_sessions": sessions,
        "deleted_otp_records": otp_records,
        "deleted_rate_limits": rate_limits
    }