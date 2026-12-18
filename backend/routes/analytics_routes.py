from decimal import Decimal

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder

from backend.routes.auth_routes import require_user

from backend.workspace_analytics import (
    sql_expense_statistics,
    sql_category_spending,
    sql_monthly_spending,
    sql_median_expense,
    sql_mom_growth
)


router = APIRouter(tags=["Financial Analytics"])


@router.get("/analytics/statistics")
def statistics_api(user=Depends(require_user)):

    return jsonable_encoder(
        sql_expense_statistics(user["user_id"]),
        custom_encoder={Decimal: str}
    )


@router.get("/analytics/category")
def category_api(user=Depends(require_user)):

    return jsonable_encoder(
        sql_category_spending(user["user_id"]),
        custom_encoder={Decimal: str}
    )


@router.get("/analytics/monthly")
def monthly_api(user=Depends(require_user)):

    return jsonable_encoder(
        sql_monthly_spending(user["user_id"]),
        custom_encoder={Decimal: str}
    )


@router.get("/analytics/median")
def median_api(user=Depends(require_user)):

    return jsonable_encoder(
        {"median": sql_median_expense(user["user_id"])},
        custom_encoder={Decimal: str}
    )


@router.get("/analytics/growth")
def growth_api(user=Depends(require_user)):

    return jsonable_encoder(
        sql_mom_growth(user["user_id"]),
        custom_encoder={Decimal: str}
    )