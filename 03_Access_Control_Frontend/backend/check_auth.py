"""Run from backend with python check_auth.py after seed.py. No secrets are printed."""
import secrets
from datetime import timedelta
from fastapi import HTTPException
from sqlalchemy import select
import auth
from database import engine, roles, users, refresh_tokens


def expect_error(code, action):
    try:
        action()
    except HTTPException as exc:
        if exc.status_code == code:
            return
        raise
    raise AssertionError(f"Expected HTTP {code}")


def check(db):
    role_id = db.execute(select(roles.c.id).where(roles.c.name == "User")).scalar_one()
    uid = db.execute(users.insert().values(
        first_name="Test", last_name="Account", phone_number="9000000000",
        email=f"check-{secrets.token_hex(8)}@example.com", role_id=role_id,
        status="active", password=auth.passwords.hash(secrets.token_hex(16))
    )).inserted_primary_key[0]
    pair = auth.issue_tokens(db, uid)
    access, refresh = pair["access_token"], pair["refresh_token"]
    user = auth.authenticate(db, access)
    if user.role != "User" or user.id != uid:
        raise AssertionError("Unexpected account")
    digest = db.execute(select(refresh_tokens.c.token_hash).where(
        refresh_tokens.c.user_id == uid)).scalar_one()
    if digest != auth._digest(refresh):
        raise AssertionError("Refresh token hash mismatch")
    print("PASS 1 - Login tokens created and refresh hash stored")
    auth.check_permission(db, user, "view_own_profile")
    expect_error(403, lambda: auth.check_permission(db, user, "view_all_users"))
    expect_error(403, lambda: auth.check_permission(db, user, "manage_roles"))
    print("PASS 2 - Profile allowed, admin actions blocked")
    expect_error(401, lambda: auth.authenticate(db, refresh))
    expect_error(401, lambda: auth.renew_access(db, access))
    print("PASS 3 - Access and refresh tokens cannot be swapped")
    past = auth._now() - timedelta(seconds=10)
    expired = auth._sign(user, "access", past)
    expect_error(401, lambda: auth.authenticate(db, expired))
    expect_error(401, lambda: auth.renew_access(db, auth._sign(user, "refresh", past)))
    fresh = auth.renew_access(db, refresh)["access_token"]
    auth.authenticate(db, fresh)
    if fresh == access:
        raise AssertionError("Expected a new token")
    print("PASS 4 - Expired tokens rejected and valid refresh succeeded")
    auth.logout(db, refresh)
    expect_error(401, lambda: auth.renew_access(db, refresh))
    print("PASS 5 - Logged-out refresh token rejected")


if __name__ == "__main__":
    if engine.dialect.name == "mysql" and engine.url.database != "access_control":
        raise RuntimeError("Expected the access_control database. Check database.py and .env")
    with engine.connect() as connection:
        transaction = connection.begin()
        try:
            check(connection)
        finally:
            transaction.rollback()
    print("Checks complete. Test transaction rolled back.")
