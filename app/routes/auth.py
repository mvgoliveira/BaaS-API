from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import select

from validators.auth_login_validator import AuthLoginValidator
from security import VerifyPassword, CreateAccessToken
from schemas.user import GetUserResponse
from deps import DbSessionDep, CurrentUserDep
from models.user import User

auth_router = APIRouter(prefix="/auth", tags=["auth"])

@auth_router.get("/me")
async def getMe(currentUser: CurrentUserDep) -> GetUserResponse:
    return currentUser
    
@auth_router.post("/login")
async def login(body: AuthLoginValidator, db: DbSessionDep):
    user = db.scalar(
        select(User).where(User.email == body.email)
    )
    
    hashedPassword = user.password if user else None
    validPassword, newHashedPassword = VerifyPassword(body.password, hashedPassword)
    
    if not user or not validPassword:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    if newHashedPassword:
        user.password = newHashedPassword
        db.commit()
    
    accessToken = CreateAccessToken(user.id)
    
    return JSONResponse(status_code=200, content={"access_token": accessToken, "token_type": "bearer"})