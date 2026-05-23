from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.database import get_db
from model.user_model import User
from schemas.account_schema import AccountCreate, AccountResponse
from schemas.common_schema import StandardResponse
from services.account_services import create_account, get_accounts_service, get_single_account
from services.auth_services import get_current_user

router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.get("/user", response_model=StandardResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):

    user_id = current_user.id

    return StandardResponse(
        success = True,
        data = user_id,
        message = f"User {user_id} is authorized"
    )


@router.post("/", status_code=201, response_model=StandardResponse)
def create_new_account(data: AccountCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    user_id = current_user.id

    account = create_account(db, data.name, user_id)

    return StandardResponse(
        success = True,
        data = AccountResponse.model_validate(account),
        message = "Account created"
    )


@router.get("/", response_model=StandardResponse)
def list_accounts(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    user_id = current_user.id

    accounts = get_accounts_service(db, user_id)
    
    return StandardResponse(
        success = True,
        data = [AccountResponse.model_validate(acc) for acc in accounts],
        message = "Done"
    )


@router.get("/{account_id}", response_model=StandardResponse)
def get_account(account_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    user_id = current_user.id

    account = get_single_account(db, account_id, user_id)
    
    return StandardResponse(
        success = True,
        data = AccountResponse.model_validate(account),
        message = "Account found"
    )