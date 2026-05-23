from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.database import get_db
from model.user_model import User
from services.auth_services import require_role
from services.account_services import disable_account
from services.transaction_services import get_all_account_transactions
from schemas.account_schema import AccountResponse
from schemas.common_schema import StandardResponse
from schemas.user_schema import UserResponse
from services.auth_services import get_users, get_accounts

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/admin-only", response_model=StandardResponse)
def admin_route(current_user: User = Depends(require_role(["admin"]))):

    return StandardResponse(
        success = True,
        data = None,
        message = f"Welcome admin {current_user.email}"
    )


@router.get("/users", response_model=StandardResponse)
def users(db: Session = Depends(get_db), current_user: User = Depends(require_role(["admin"]))):

    users = get_users(db)

    return StandardResponse(
        success = True,
        data = [UserResponse.model_validate(user) for user in users],
        message = "Done"
    )


@router.get("/accounts", response_model=StandardResponse)
def accounts(db: Session = Depends(get_db), current_user: User = Depends(require_role(["admin"]))):

    accounts = get_accounts(db)

    return StandardResponse(
        success = True,
        data = [AccountResponse.model_validate(acc) for acc in accounts],
        message = "Done"
    )


@router.get("/transactions")
def get_transactions(account_id: int | None = None, type: str = None, page: int = 1, limit: int = 10, db: Session = Depends(get_db), current_user: User = Depends(require_role(["admin"]))):

    transactions = get_all_account_transactions(db, account_id, type, page, limit)

    return StandardResponse(
        success = True,
        data = transactions,
        message = "Done"
    )


@router.put("/{account_id}", response_model=StandardResponse)
def disable_single_account(account_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(["admin"]))):

    account = disable_account(db, account_id)

    return StandardResponse(
        success = True,
        data = AccountResponse.model_validate(account),
        message = "Account disabled"
    )