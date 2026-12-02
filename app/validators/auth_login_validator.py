from pydantic import BaseModel, EmailStr, constr

class AuthLoginValidator(BaseModel):
    email: EmailStr
    password: str = constr(min_length=8)