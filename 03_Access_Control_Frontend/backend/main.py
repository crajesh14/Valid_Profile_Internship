"""Module 2, Step 15. Run from the backend folder."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError

import auth
from database import engine, roles, users
from schemas import Profile, Register, Login, SessionToken
from seed import seed_database
from admin_users import router as user_router
from role_routes import router as role_router


@asynccontextmanager
async def lifespan(app):
    seed_database()
    yield
    engine.dispose()


app = FastAPI(title="Valid Profile | Access Control", lifespan=lifespan)


@app.middleware("http")
async def no_store(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid_input(request, exc):
    # Exclude raw input so validation responses cannot echo passwords or tokens.
    return JSONResponse(status_code=422, content={"detail": [
        {"field": ".".join(map(str, err["loc"][1:])), "message": err["msg"]}
        for err in exc.errors()
    ]})


@app.exception_handler(IntegrityError)
async def conflict(request, exc):
    if getattr(exc.orig, "errno", None) == 1062 or "UNIQUE constraint failed: users.email" in str(exc.orig):
        return JSONResponse(status_code=409, content={"detail": "Email already registered"})
    return JSONResponse(status_code=409, content={"detail": "Database constraint conflict"})


def profile_values(body: Profile):
    values = body.model_dump(exclude={"password"})
    values["email"] = body.email.lower()
    return values


@app.post("/register", status_code=201, tags=["Authentication"])
def register(body: Register):
    hashed = auth.passwords.hash(body.password.get_secret_value())
    with engine.begin() as db:
        role_id = db.execute(select(roles.c.id).where(roles.c.name == "User")).scalar_one()
        result = db.execute(users.insert().values(**profile_values(body), password=hashed,
                                                  role_id=role_id, status="active"))
        return {"message": "User registered", "id": result.inserted_primary_key[0]}


@app.post("/login", tags=["Authentication"])
def login(body: Login):
    with engine.begin() as db:
        account = db.execute(select(users.c.id, users.c.password, users.c.status)
                             .where(users.c.email == body.email.lower())).first()
        hashed = account.password if account else auth.dummy_hash
        valid = auth.passwords.verify(body.password.get_secret_value(), hashed)
        if not account or not valid or account.status != "active":
            raise auth.unauthorized("Invalid email or password")
        return auth.issue_tokens(db, account.id)


@app.post("/refresh", tags=["Authentication"])
def refresh(body: SessionToken):
    with engine.begin() as db:
        return auth.renew_access(db, body.refresh_token.get_secret_value())


@app.post("/logout", tags=["Authentication"])
def logout(body: SessionToken):
    with engine.begin() as db:
        return auth.logout(db, body.refresh_token.get_secret_value())


@app.get("/users/me", tags=["My profile"])
def my_profile(user=Depends(auth.require_permission("view_own_profile"))):
    return dict(user._mapping)


@app.put("/users/me", tags=["My profile"])
def update_profile(body: Profile, user=Depends(auth.require_permission("update_own_profile"))):
    with engine.begin() as db:
        db.execute(users.update().where(users.c.id == user.id).values(**profile_values(body)))
        return dict(auth.active_user(db, user.id)._mapping)


@app.get("/users", tags=["User management"])
def list_users(search: str = Query("", max_length=100), limit: int = Query(20, ge=1, le=100),
               offset: int = Query(0, ge=0), user=Depends(auth.require_permission("view_all_users"))):
    query = select(users.c.id, users.c.first_name, users.c.last_name, users.c.email,
                   users.c.phone_number, users.c.status, users.c.role_id, roles.c.name.label("role")
                   ).select_from(users.join(roles, users.c.role_id == roles.c.id))
    if search.strip():
        query = query.where(or_(*(field.contains(search.strip(), autoescape=True)
                                  for field in (users.c.first_name, users.c.last_name, users.c.email))))
    with engine.connect() as db:
        return [dict(row) for row in db.execute(query.order_by(users.c.id)
                                                .limit(limit).offset(offset)).mappings()]


# Keep the literal /users/me routes ahead of /users/{user_id}.
app.include_router(user_router)
app.include_router(role_router)
