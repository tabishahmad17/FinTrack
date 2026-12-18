import mysql.connector

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from backend.routes.auth_routes import router as auth_router
from backend.routes.expense_routes import router as expense_router
from backend.routes.budget_routes import router as budget_router
from backend.routes.analytics_routes import router as analytics_router


load_dotenv()

app = FastAPI(
    title="FinTrack API",
    version="1.0.0"
)


# Register Routers

app.include_router(auth_router)
app.include_router(expense_router)
app.include_router(budget_router)
app.include_router(analytics_router)


# Exception Handling

@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):

    return JSONResponse(
        status_code=422,
        content={"detail": "Invalid input"}
    )


@app.exception_handler(mysql.connector.Error)
async def database_error(request, exc):

    return JSONResponse(
        status_code=503,
        content={"detail": "Database unavailable"}
    )


# System APIs

@app.get("/", tags=["System"])
def home():

    return {"message": "Welcome to FinTrack API"}


@app.get("/health", tags=["System"])
def health_check():

    return {"status": "running"}