from sqlalchemy.orm import Session
from model.account_model import Account
from model.transaction_model import Transaction
from services.transaction_services import get_account
from exceptions.custom_exceptions import (
    BadRequestException,
    NotFoundException,
    ForbiddenException,
    InternalServerException
)

def get_accounts_service(db: Session, user_id: int):

    accounts = db.query(Account).filter(Account.user_id == user_id, Account.is_active == True).all()

    return accounts

def create_account(db: Session, name: str, user_id: int):

    try:

        new_account = Account(
            name=name,
            user_id=user_id
        )

        db.add(new_account)
        db.commit()
        db.refresh(new_account)

        return new_account
    
    except Exception:

        db.rollback()
        raise InternalServerException("Failed to create account")

def get_single_account(db: Session, account_id: int, user_id: int):

    account = get_account(db, account_id)

    if not account:
        raise NotFoundException("Account not found")

    if account.user_id != user_id:
        raise ForbiddenException("Not allowed")
    
    return account

def disable_account(db: Session, account_id: int):

    account = get_account(db, account_id)

    if not account:
        raise NotFoundException("Account does not exist")

    # if account.user_id != user_id:
    #     raise ForbiddenException("Not allowed")
    
    if not account.is_active:
        raise BadRequestException("Account already disabled")
    
    if account.balance > 0:
        raise BadRequestException("Account cannot be disabled with remaining balance")

    account.is_active = False

    transaction = Transaction(
        from_account_id=account.id,
        amount=0,
        type="account_deactivated",
        status="success"
    )

    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    return account