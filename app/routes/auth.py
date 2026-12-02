from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from typing import Annotated
from models.user import User
from deps import TokenDep, DbSession
from security import DecodeAccessToken

from jwt.exceptions import InvalidTokenError


auth_router = APIRouter(prefix="/auth", tags=["auth"])

@auth_router.post("/token")
async def getToken(token: TokenDep):
    return JSONResponse(status_code=200, content={"token": token})

async def getCurrentUser(token: TokenDep, db: DbSession) -> User:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token is invalid or expired",
        headers={"WWW-Authenticate": "Bearer"},
    )
        
    try:
        payload = await DecodeAccessToken(token)
        userId = int(payload.get("sub"))
    except (InvalidTokenError, ValueError, TypeError):
        raise credentials_error
    
    user = db.get(User, userId)
    if user is None:
        raise credentials_error
    return user

@auth_router.get("/me")
async def getMe(currentUser: Annotated[User, Depends(getCurrentUser)]):
    return currentUser
    
@auth_router.post("/login")
async def login(db: DbSession, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = db.scalar(
        select(User).where(User.email == form_data.username)
    )
    
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return JSONResponse(status_code=200, content={"message": "Login successful"})