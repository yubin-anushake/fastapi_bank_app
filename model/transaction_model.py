from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime, UTC
from db.database import Base

class Transaction(Base):
    
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    from_account_id = Column(Integer, nullable=True)
    to_account_id = Column(Integer, nullable=True)
    amount = Column(Integer, nullable=False)
    type = Column(String, nullable=False)
    status = Column(String, nullable=False)
    reference_id = Column(String, unique=True, nullable=True)
    created_at = Column(DateTime, default=datetime.now(UTC))