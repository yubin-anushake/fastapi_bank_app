from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime

class AccountCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)

class AccountResponse(BaseModel):

    id: int
    name: str
    balance: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)