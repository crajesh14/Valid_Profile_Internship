import os
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer
from passlib.hash import bcrypt_sha256
from database import engine, users

key = os.environ["SECRET_KEY"]
algorithm = os.environ["ALGORITHM"]
minutes = int(os.environ["EXPIRE_MINUTES"])
if len(key) < 32 or algorithm != "HS256" or minutes < 1:
    raise ValueError("Check SECRET_KEY, ALGORITHM and EXPIRE_MINUTES")

bearer = HTTPBearer(auto_error=False)
# Passlib uses SHA-256 before bcrypt to handle longer passwords.
passwords = bcrypt_sha256
dummy_hash = passwords.hash("dummy password")


def unauthorized(message):
    return HTTPException(401, message, headers={"WWW-Authenticate": "Bearer"})


def issue_token(user):
    expiry = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    return jwt.encode({"sub": str(user.id), "role": user.role, "exp": expiry},
                      key, algorithm=algorithm)


def current_user(request: Request, credentials=Depends(bearer)):
    if not credentials:
        raise unauthorized("Invalid token" if request.headers.get("authorization") else "Token missing")
    try:
        claims = jwt.decode(credentials.credentials, key, algorithms=[algorithm],
                            options={"require": ["sub", "role", "exp"]})
        user_id = int(claims["sub"])
    except jwt.ExpiredSignatureError:
        raise unauthorized("Token expired")
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized("Invalid token")
    with engine.connect() as db:
        user = db.execute(users.select().where(users.c.id == user_id)).first()
    if not user or user.status != "active" or user.role != claims["role"]:
        raise unauthorized("Invalid token")
    return user
