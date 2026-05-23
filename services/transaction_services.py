from sqlalchemy.orm import Session
from model.account_model import Account
from model.transaction_model import Transaction
from schemas.transaction_schema import TransactionResponse
from exceptions.custom_exceptions import NotFoundException
from exceptions.custom_exceptions import (
    AppException,
    NotFoundException,
    BadRequestException,
    ForbiddenException,
    InternalServerException
)

def validate_amount(amount):

    if amount <= 0 :
        raise BadRequestException("Amount must be greater than zero")

def get_account(db: Session, account_id):

    return db.query(Account).filter(
        Account.id == account_id,
        Account.is_active == True
    ).first()

def deposit_money(db: Session, account_id: int, user_id: int, amount: int):

    validate_amount(amount)
    
    try:

        account = get_account(db, account_id)

        if not account:
            raise NotFoundException("Account not found")
            
        if account.user_id != user_id:
            raise ForbiddenException("Not allowed")
        
        account.balance += amount

        transaction = Transaction(
            to_account_id = account_id,
            amount = amount,
            type = "deposit",
            status = "success"
        )

        db.add(transaction)
        db.commit()
        db.refresh(account)
        db.refresh(transaction)

    except AppException:

        db.rollback()
        raise

    except Exception:

        db.rollback()

        failed = Transaction(
            to_account_id = account_id,
            amount = amount,
            type = "deposit",
            status = "failed"
        )

        db.add(failed)
        db.commit()

        raise InternalServerException("Internal server error")

    return transaction


def withdraw_money(db: Session, account_id: int, user_id: int, amount: int):

    validate_amount(amount)

    try:

        account = get_account(db, account_id)

        if not account:
            raise NotFoundException("Account not found")
            
        if account.user_id != user_id:
            raise ForbiddenException("Not allowed")

        if account.balance < amount:
            raise BadRequestException("Insufficient funds")
            
        account.balance -= amount

        transaction = Transaction(
            from_account_id = account_id,
            amount = amount,
            type = "withdraw",
            status = "success"
        )

        db.add(transaction)
        db.commit()
        db.refresh(account)
        db.refresh(transaction)

    except AppException:

        db.rollback()
        raise

    except Exception:

        db.rollback()

        failed = Transaction(
            from_account_id = account_id,
            amount = amount,
            type = "withdraw",
            status = "failed"
        )

        db.add(failed)
        db.commit()

        raise InternalServerException("Internal server error")
    
    return transaction


def transfer_money(db: Session, from_id: int, user_id: int, to_id: int, reference_id: str, amount: int):

    validate_amount(amount)

    if from_id == to_id:
        raise BadRequestException("Cannot transfer to same account")

    try:

        existing_id = db.query(Transaction).filter(
            Transaction.reference_id == reference_id
        ).first()

        if existing_id:
            if existing_id.status == "success":
                return existing_id
            if existing_id.status == "failed":
                existing_id.reference_id = None

        first_id, second_id = sorted([from_id, to_id])

        acc1 = db.query(Account).filter(
            Account.id == first_id,
            Account.is_active == True
        ).with_for_update().first()

        acc2 = db.query(Account).filter(
            Account.id == second_id,
            Account.is_active == True
        ).with_for_update().first()

        if not acc1 or not acc2:
            raise BadRequestException("Invalid account")
                
        if from_id == acc1.id:
            sender, receiver = acc1, acc2
        else:
            sender, receiver = acc2, acc1
            
        if sender.user_id != user_id:
            raise ForbiddenException("Not allowed")

        if sender.balance < amount:
            raise BadRequestException("Insufficient funds")
                
        sender.balance -= amount
        receiver.balance += amount

        transaction = Transaction(
            from_account_id = from_id,
            to_account_id = to_id,
            amount = amount,
            type = "transfer",
            status = "success",
            reference_id = reference_id
        )
                
        db.add(transaction)
        db.commit()
        db.refresh(transaction)

    except AppException:

        db.rollback()
        raise
    
    except Exception:

        db.rollback()

        failed = Transaction(
                from_account_id = from_id,
                to_account_id = to_id,
                amount = amount,
                type = "transfer",
                status = "failed",
                reference_id = reference_id
        )

        db.add(failed)
        db.commit()

        raise InternalServerException("Internal server error")
    
    return transaction


def get_account_transactions(db: Session, account_id: int, user_id: int, type: str = None, page: int = 1, limit: int = 10):

    account = get_account(db, account_id)

    if not account:
        raise NotFoundException("Account not found")
    
    if account.user_id != user_id:
        raise ForbiddenException("Not allowed")

    query = db.query(Transaction).filter(
        (Transaction.from_account_id == account_id) |
        (Transaction.to_account_id == account_id)
    )

    if type:
        query = query.filter(Transaction.type == type)

    offset = (page - 1) * limit
    total = query.count()
    transactions = query.offset(offset).limit(limit).all()

    return {
        "transactions": [TransactionResponse.model_validate(tx) for tx in transactions], 
        "page": page,
        "limit": limit,
        "total": total
    }

def get_all_account_transactions(db: Session, account_id: int | None = None, type: str = None, page: int = 1, limit: int = 10):
    
    query = db.query(Transaction)

    if account_id:
        query = query.filter((Transaction.from_account_id == account_id) | (Transaction.to_account_id == account_id))

    if type:
        query = query.filter(Transaction.type == type)

    offset = (page - 1) * limit
    total = query.count()
    transactions = query.offset(offset).limit(limit).all()

    return {
        "transactions": [TransactionResponse.model_validate(tx) for tx in transactions], 
        "page": page,
        "limit": limit,
        "total": total
    }