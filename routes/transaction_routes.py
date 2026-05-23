from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.database import get_db
from model.user_model import User
from services.auth_services import get_current_user
from services.transaction_services import deposit_money, withdraw_money, transfer_money, get_account_transactions
from schemas.transaction_schema import DepositRequest, WithdrawRequest, TransferRequest, TransactionResponse
from schemas.common_schema import StandardResponse

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.post("/deposit")
def deposit(data: DepositRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    user_id = current_user.id

    result = deposit_money(db, data.account_id, user_id, data.amount)

    return StandardResponse(
        success = True,
        data = TransactionResponse.model_validate(result),
        message = "Deposited successfully"
    )


@router.post("/withdraw")
def withdraw(data: WithdrawRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    user_id = current_user.id

    result = withdraw_money(db, data.account_id, user_id, data.amount)

    return StandardResponse(
        success = True,
        data = TransactionResponse.model_validate(result),
        message = "Withdrawn successfully"
    )


@router.post("/transfer")
def transfer(data: TransferRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    user_id = current_user.id

    result = transfer_money(db, data.from_account_id, user_id, data.to_account_id, data.reference_id, data.amount)
    
    return StandardResponse(
        success = True,
        data = TransactionResponse.model_validate(result),
        message = "Transferred successfully"
    )


@router.get("/{account_id}")
def get_transactions(account_id: int, type: str = None, page: int = 1, limit: int = 10, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    user_id = current_user.id

    transactions = get_account_transactions(db, account_id, user_id, type, page, limit)

    return StandardResponse(
        success = True,
        data = transactions,
        message = "Done"
    )