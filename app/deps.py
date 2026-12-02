from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from jwt.exceptions import InvalidTokenError

from db.session import get_db
from models.user import User
from security import DecodeAccessToken

bearer_scheme = HTTPBearer()

DbSessionDep = Annotated[Session, Depends(get_db)]
TokenDep = Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)]

async def getCurrentUser(token: TokenDep, db: DbSessionDep) -> User:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token is invalid or expired",
        headers={"WWW-Authenticate": "Bearer"},
    )
        
    try:
        payload = DecodeAccessToken(token.credentials)
        userId = int(payload.get("sub"))
    except (InvalidTokenError, ValueError, TypeError):
        raise credentials_error
    
    user = db.get(User, userId)
    if user is None:
        raise credentials_error
    return user

CurrentUserDep = Annotated[User, Depends(getCurrentUser)]