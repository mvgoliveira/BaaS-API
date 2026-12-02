from datetime import datetime

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict
from validators.user_register_validator import UserRegisterValidator
from validators.user_find_validator import UserFindValidator

from sqlalchemy import select
from deps import DbSession
from models.user import User

users_router = APIRouter(prefix="/users", tags=["users"])


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int | None = None
    uf: str | None = None
    created_at: datetime | None = None


class UsersListResponse(BaseModel):
    users: list[UserResponse]


@users_router.post("/users")
async def create_user(body: UserRegisterValidator):
    dict_body = dict(body)
    return JSONResponse(status_code=201, content={"message": "User created successfully", "att": dict_body})

@users_router.get("/users", response_model=UsersListResponse)
async def get_users(db: DbSession):
    users = db.scalars(select(User)).all()
    return {"users": users}

@users_router.get("/users/{user_id}")
async def get_user(body: UserFindValidator):
    return JSONResponse(status_code=404, content={"message": "User not found"})