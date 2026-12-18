import mysql.connector

from fastapi import APIRouter, HTTPException, Response, Depends
from fastapi.security import HTTPBearer
from pydantic import BaseModel, Field, SecretStr

from backend.auth import register_user, login_user
from backend.auth_limits import allow_auth_attempt, allow_code_request

from backend.workspace_sessions import (
    create_session,
    get_session_user,
    revoke_session
)

from backend.email_verification import (
    normalize_email,
    create_verification_code,
    verify_email_code
)

from backend.email_service import send_verification_email
from backend.workspace_expenses import execute_read


router = APIRouter(tags=["Authentication"])

bearer_scheme = HTTPBearer(auto_error=False)


class Credentials(BaseModel):

    email: str = Field(min_length=1, max_length=254)
    password: SecretStr = Field(min_length=1, max_length=128)


class EmailInput(BaseModel):

    email: str = Field(min_length=1, max_length=254)


class RegisterCredentials(Credentials):

    otp: SecretStr = Field(min_length=6, max_length=6)


@router.post("/auth/send-code")
def send_code(data: EmailInput):

    try:

        email = normalize_email(data.email)

        if not allow_code_request(email):

            raise HTTPException(
                status_code=429,
                detail="OTP request limit reached. Try again later."
            )

        existing_users = execute_read(
            "SELECT user_id FROM users WHERE email = %s",
            (email,)
        )

        if not existing_users:

            code = create_verification_code(email)

            send_verification_email(email, code)

        return {
            "message": (
                "If this email is eligible, "
                "a verification code has been sent."
            )
        }

    except ValueError as e:

        raise HTTPException(status_code=400, detail=str(e))

    except (RuntimeError, mysql.connector.Error):

        raise HTTPException(
            status_code=503,
            detail="Verification service unavailable"
        ) from None


@router.post("/auth/register", status_code=201)
def register(data: RegisterCredentials):

    try:

        email = normalize_email(data.email)

        if not allow_auth_attempt("register", email):

            raise HTTPException(
                status_code=429,
                detail="Too many attempts. Try again later."
            )

        password = data.password.get_secret_value()

        if len(password) < 10:

            raise HTTPException(
                status_code=400,
                detail="Use a password of at least 10 characters"
            )

        if not verify_email_code(
            email,
            data.otp.get_secret_value()
        ):

            raise HTTPException(
                status_code=400,
                detail="Invalid or expired OTP"
            )

        user_id = register_user(email, password)

        return {
            "message": "Account created successfully",
            "user_id": user_id
        }

    except ValueError as e:

        raise HTTPException(status_code=400, detail=str(e))

    except (RuntimeError, mysql.connector.Error):

        raise HTTPException(
            status_code=503,
            detail="Registration service unavailable"
        ) from None


@router.post("/auth/login")
def login(data: Credentials, response: Response):

    try:

        if not allow_auth_attempt("login", data.email):

            raise HTTPException(
                status_code=429,
                detail="Too many attempts. Please try again later.",
                headers={"Retry-After": "60"}
            )

        user = login_user(
            data.email,
            data.password.get_secret_value()
        )

        if user is None:

            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        token = create_session(user["user_id"])

        response.headers["Cache-Control"] = "no-store"

        return {
            "message": "Login successful",
            "access_token": token,
            "token_type": "bearer",
            "user": user
        }

    except mysql.connector.Error:

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        ) from None


def require_user(credentials=Depends(bearer_scheme)):

    if credentials is None:

        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:

        user = get_session_user(
            credentials.credentials
        )

    except mysql.connector.Error:

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        ) from None

    if user is None:

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user


@router.get("/auth/me")
def profile(response: Response, user=Depends(require_user)):

    response.headers["Cache-Control"] = "no-store"

    return user


@router.post("/auth/logout")
def logout(
    user=Depends(require_user),
    credentials=Depends(bearer_scheme)
):

    try:

        revoke_session(credentials.credentials)

        return {"message": "Logout successful"}

    except mysql.connector.Error:

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        ) from None