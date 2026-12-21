"""Project 03 authentication. Call issue_tokens, renew_access and logout inside engine.begin()."""
import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from passlib.hash import bcrypt_sha256
from sqlalchemy import select

# Importing database loads backend/.env before we read the settings.
from database import engine, users, roles, permissions, role_permissions, refresh_tokens

ACCESS_KEY = os.environ["SECRET_KEY"]
REFRESH_KEY = os.environ["REFRESH_SECRET_KEY"]
ACCESS_MINUTES = int(os.environ["EXPIRE_MINUTES"])
REFRESH_DAYS = int(os.environ["REFRESH_TOKEN_EXPIRE_DAYS"])
if (ACCESS_KEY == REFRESH_KEY or min(len(ACCESS_KEY), len(REFRESH_KEY)) < 32
        or os.environ["ALGORITHM"] != "HS256" or min(ACCESS_MINUTES, REFRESH_DAYS) < 1):
    raise RuntimeError("Check the two distinct secret keys, HS256 and expiry settings in .env")

passwords = bcrypt_sha256
dummy_hash = passwords.hash(secrets.token_hex(16))
bearer = HTTPBearer(auto_error=False)


def unauthorized(message):
    return HTTPException(401, message, headers={"WWW-Authenticate": "Bearer"})


def _now():
    return datetime.now(timezone.utc)


def _digest(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _sign(user, kind, expiry):
    claims = {"sub": str(user.id), "type": kind, "exp": expiry,
              "jti": secrets.token_hex(16)}
    if kind == "access":
        claims["role"] = user.role
    key = ACCESS_KEY if kind == "access" else REFRESH_KEY
    return jwt.encode(claims, key, algorithm="HS256")


def _verify(token, kind):
    required = ["sub", "type", "exp", "jti"]
    if kind == "access":
        required.append("role")
    key = ACCESS_KEY if kind == "access" else REFRESH_KEY
    try:
        claims = jwt.decode(token, key, algorithms=["HS256"], options={"require": required})
        if claims["type"] != kind or not claims["sub"].isdecimal():
            raise ValueError
        return claims
    except jwt.ExpiredSignatureError:
        raise unauthorized("Token expired" if kind == "access" else "Refresh token expired")
    except (jwt.InvalidTokenError, TypeError, ValueError, AttributeError):
        raise unauthorized("Invalid token" if kind == "access" else "Invalid refresh token")


def active_user(db, user_id):
    # Never return the password hash from this query.
    query = select(
        users.c.id, users.c.first_name, users.c.last_name, users.c.email,
        users.c.phone_number, users.c.status, users.c.role_id, roles.c.name.label("role")
    ).select_from(users.join(roles, users.c.role_id == roles.c.id)).where(
        users.c.id == user_id, users.c.status == "active")
    user = db.execute(query).first()
    if user is None:
        raise unauthorized("Account unavailable")
    return user


def _access(user):
    token = _sign(user, "access", _now() + timedelta(minutes=ACCESS_MINUTES))
    return {"access_token": token, "token_type": "bearer", "expires_in": ACCESS_MINUTES * 60}


def issue_tokens(db, user_id):
    """After password verification, create a new login session."""
    user = active_user(db, user_id)
    expiry = _now() + timedelta(days=REFRESH_DAYS)
    token = _sign(user, "refresh", expiry)
    # MySQL DATETIME stores UTC without a timezone marker.
    db.execute(refresh_tokens.insert().values(
        user_id=user.id, token_hash=_digest(token), expires_at=expiry.replace(tzinfo=None)))
    return {**_access(user), "refresh_token": token}


def _session(db, token):
    claims = _verify(token, "refresh")
    row = db.execute(select(refresh_tokens.c.id, refresh_tokens.c.user_id).where(
        refresh_tokens.c.user_id == int(claims["sub"]),
        refresh_tokens.c.token_hash == _digest(token),
        refresh_tokens.c.expires_at > _now().replace(tzinfo=None)
    ).with_for_update()).first()
    if row is None:
        raise unauthorized("Invalid or revoked refresh token")
    return row


def renew_access(db, token):
    session = _session(db, token)
    return _access(active_user(db, session.user_id))


def logout(db, token):
    session = _session(db, token)
    db.execute(refresh_tokens.delete().where(refresh_tokens.c.id == session.id))
    return {"message": "Logged out successfully"}


def authenticate(db, token):
    claims = _verify(token, "access")
    user = active_user(db, int(claims["sub"]))
    if claims["role"] != user.role:
        raise unauthorized("Role changed. Refresh your access token.")
    return user


def current_user(credentials=Depends(bearer)):
    if not credentials:
        raise unauthorized("Token missing")
    with engine.connect() as db:
        return authenticate(db, credentials.credentials)


def check_permission(db, user, name):
    if name == "manage_roles" and user.role != "Admin":
        raise HTTPException(403, "Admin role required")
    query = select(permissions.c.id).select_from(
        role_permissions.join(permissions, role_permissions.c.permission_id == permissions.c.id)
    ).where(role_permissions.c.role_id == user.role_id, permissions.c.name == name)
    if db.execute(query).first() is None:
        raise HTTPException(403, "Permission denied")


def require_permission(name):
    """Example route argument: user=Depends(require_permission("view_all_users"))."""
    def guard(user=Depends(current_user)):
        with engine.connect() as db:
            check_permission(db, user, name)
        return user
    return guard
