from pydantic import BaseModel, ConfigDict, Field

class DepositRequest(BaseModel):

    account_id: int
    amount: int = Field(..., gt=0)

class WithdrawRequest(BaseModel):

    account_id: int
    amount: int = Field(..., gt=0)

class TransferRequest(BaseModel):

    from_account_id: int
    to_account_id: int
    amount: int = Field(..., gt=0)
    reference_id: str = Field(..., min_length=2)

class TransactionResponse(BaseModel):
    
    from_account_id: int | None
    to_account_id: int | None
    amount: int
    type: str
    status: str

    model_config = ConfigDict(from_attributes=True)