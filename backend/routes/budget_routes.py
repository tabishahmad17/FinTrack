from decimal import Decimal

from fastapi import APIRouter, HTTPException, Depends
from fastapi.encoders import jsonable_encoder

from backend.routes.auth_routes import require_user
from backend.routes.schemas import AmountInput

from backend.workspace_budget import (
    save_user_budget,
    load_user_budgets
)


router = APIRouter(tags=["Budget Management"])


@router.get("/budgets")
def view_budgets_api(user=Depends(require_user)):

    return jsonable_encoder(
        load_user_budgets(user["user_id"]),
        custom_encoder={Decimal: str}
    )


@router.put("/budgets/{month}")
def save_budget_api(
    month: str,
    data: AmountInput,
    user=Depends(require_user)
):

    try:

        save_user_budget(
            user["user_id"],
            month,
            data.amount
        )

        return {
            "message": "Budget saved successfully",
            "month": month,
            "amount": str(data.amount)
        }

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )