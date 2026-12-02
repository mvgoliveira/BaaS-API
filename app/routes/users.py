from fastapi import APIRouter
from fastapi.responses import JSONResponse
from validators.user_register_validator import UserRegisterValidator

from sqlalchemy import select
from deps import DbSessionDep
from models.user import User
from security import HashPassword

users_router = APIRouter(prefix="/users", tags=["users"])


@users_router.post("")
async def create_user(body: UserRegisterValidator, db: DbSessionDep):
    user = User(name=body.name, email=body.email, password=HashPassword(body.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@users_router.get("")
async def get_users(db: DbSessionDep):
    users = db.scalars(select(User)).all()
    return users

@users_router.get("/{user_id}")
async def get_user(user_id: int, db: DbSessionDep):
    if user_id <= 0 or user_id is None:
        return JSONResponse(status_code=400, content={"message": "Invalid user ID"})
    
    user = db.scalar(select(User).where(User.id == user_id))
    if user is None:
        return JSONResponse(status_code=404, content={"message": "User not found"})
    
    return user

@users_router.delete("/{user_id}")
async def delete_user(user_id: int, db: DbSessionDep):
    if user_id <= 0 or user_id is None:
        return JSONResponse(status_code=400, content={"message": "Invalid user ID"})
    
    user = db.scalar(select(User).where(User.id == user_id))
    if user is None:
        return JSONResponse(status_code=404, content={"message": "User not found"})
    
    db.delete(user)
    db.commit()
    return JSONResponse(status_code=200, content={"message": "User deleted successfully"})
