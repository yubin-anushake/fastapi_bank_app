from pydantic import BaseModel
from typing import Any

class StandardResponse(BaseModel):
    
    success: bool
    data: Any = None
    message: str