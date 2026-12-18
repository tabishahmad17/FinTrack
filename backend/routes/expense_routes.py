from fastapi import APIRouter, HTTPException, Depends

from backend.routes.auth_routes import require_user
from backend.routes.schemas import AmountInput, ExpenseInput

from backend.models import Expense
from backend.utils import is_duplicate

from backend.workspace_expenses import (
    insert_user_expense,
    load_user_expenses,
    update_user_expense,
    delete_user_expense,
    execute_read
)


router = APIRouter(tags=["Expense Management"])


@router.get("/expenses")
def view_expenses_api(user=Depends(require_user)):

    expenses = load_user_expenses(user["user_id"])

    return [
        expense.to_dict()
        for expense in expenses
    ]


@router.post("/expenses", status_code=201)
def add_expense_api(
    data: ExpenseInput,
    user=Depends(require_user)
):

    try:

        expense = Expense(
            data.date,
            data.category,
            data.description,
            data.amount
        )

        expenses = load_user_expenses(user["user_id"])

        if is_duplicate(expense, expenses):

            if not data.allow_duplicate:

                raise HTTPException(
                    status_code=409,
                    detail="Possible duplicate expense"
                )

        insert_user_expense(user["user_id"], expense)

        return {
            "message": "Expense added successfully",
            "expense": expense.to_dict()
        }

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.put("/expenses/{expense_id}/amount")
def edit_expense_api(
    expense_id: str,
    data: AmountInput,
    user=Depends(require_user)
):

    try:

        affected_rows = update_user_expense(
            user["user_id"],
            expense_id,
            data.amount
        )

        if affected_rows == 0:

            rows = execute_read(
                """
                SELECT id FROM user_expenses
                WHERE id = %s AND user_id = %s
                """,
                (expense_id, user["user_id"])
            )

            if not rows:

                raise HTTPException(
                    status_code=404,
                    detail="Expense not found"
                )

            return {"message": "Amount unchanged"}

        return {"message": "Expense updated successfully"}

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.delete("/expenses/{expense_id}")
def delete_expense_api(
    expense_id: str,
    user=Depends(require_user)
):

    affected_rows = delete_user_expense(
        user["user_id"],
        expense_id
    )

    if affected_rows == 0:

        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    return {"message": "Expense deleted successfully"}