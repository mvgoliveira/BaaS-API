from pydantic import BaseModel, Field

class UserFindValidator(BaseModel):
    id: int = Field(..., gt=0)