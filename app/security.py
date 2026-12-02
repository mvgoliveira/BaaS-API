import os
import jwt

from datetime import datetime, timezone, timedelta
from pwdlib import PasswordHash

ACCESS_TOKEN_TTL = timedelta(minutes=30)
SECRET_KEY = os.environ.get("JWT_SECRET")

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummy_password")

def VerifyPassword(plain_password: str, hashed_password: str) -> tuple[bool, str | None]:
    if hashed_password is None:
        password_hash.verify(plain_password, DUMMY_HASH)
        return False, None
    return password_hash.verify_and_update(plain_password, hashed_password)

def HashPassword(plain_password: str) -> str:
    return password_hash.hash(plain_password)

def CreateAccessToken(user_id: int):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + ACCESS_TOKEN_TTL,
        "type": "access",
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def DecodeAccessToken(token: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=["HS256"],
            options={"require": ["exp", "iat", "sub"]}
        )
        
        if payload.get("type") != "access":
            raise Exception("Invalid token type")
        return payload
    except jwt.ExpiredSignatureError:
        raise Exception("Token has expired")
    except jwt.InvalidTokenError:
        raise Exception("Invalid token")