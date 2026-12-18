from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr
from sqlalchemy.exc import IntegrityError
from database import engine, users
from auth import current_user, issue_token, passwords, dummy_hash, unauthorized

app = FastAPI(title="JWT User API")


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: EmailStr = Field(max_length=254)
    phone_number: str = Field(pattern=r"^[0-9]{10}$")


class Register(Profile):
    password: SecretStr = Field(min_length=8, max_length=128)


class Login(BaseModel):
    email: EmailStr
    password: SecretStr = Field(max_length=128)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return JSONResponse(status_code=422, content={"detail": [
        {"field": e["loc"][-1], "message": e["msg"]} for e in exc.errors()]})


@app.exception_handler(IntegrityError)
async def conflict(request, exc):
    return JSONResponse(status_code=409, content={"detail": "Email already registered"})


def public(row):
    return {k: v for k, v in row._mapping.items() if k != "password"}


def profile_values(body):
    values = body.model_dump(exclude={"password"})
    values["email"] = body.email.lower()
    return values


@app.post("/register", status_code=201)
@app.post("/users", status_code=201)
def register(body: Register):
    values = profile_values(body)
    values["password"] = passwords.hash(body.password.get_secret_value())
    with engine.begin() as db:
        result = db.execute(users.insert().values(**values))
        return {"id": result.inserted_primary_key[0], "message": "User registered"}


@app.post("/login")
def login(body: Login):
    with engine.connect() as db:
        row = db.execute(users.select().where(users.c.email == body.email.lower())).first()
    valid = passwords.verify(body.password.get_secret_value(), row.password if row else dummy_hash)
    if not row or not valid or row.status != "active":
        raise unauthorized("Invalid email or password")
    return {"access_token": issue_token(row), "token_type": "bearer"}


@app.get("/users/me")
def me(user=Depends(current_user)):
    return public(user)


@app.get("/users")
def list_users(limit: int = Query(10, ge=1, le=100), offset: int = Query(0, ge=0),
               user=Depends(current_user)):
    query = users.select().order_by(users.c.id).limit(limit).offset(offset)
    if user.role != "admin":
        query = query.where(users.c.id == user.id)
    with engine.connect() as db:
        return [public(row) for row in db.execute(query)]


def check_access(user, user_id):
    if user.id != user_id and user.role != "admin":
        raise HTTPException(403, "Access denied")


def find(db, user_id):
    row = db.execute(users.select().where(users.c.id == user_id)).first()
    if not row:
        raise HTTPException(404, "User not found")
    return row


@app.get("/users/{user_id}")
def get_user(user_id: int, user=Depends(current_user)):
    check_access(user, user_id)
    with engine.connect() as db:
        return public(find(db, user_id))


@app.put("/users/{user_id}")
def update_user(user_id: int, body: Profile, user=Depends(current_user)):
    check_access(user, user_id)
    with engine.begin() as db:
        find(db, user_id)
        db.execute(users.update().where(users.c.id == user_id).values(**profile_values(body)))
        return public(find(db, user_id))


@app.patch("/users/{user_id}/status")
def toggle_status(user_id: int, user=Depends(current_user)):
    if user.role != "admin" or user.id == user_id:
        raise HTTPException(403, "Only admins can toggle other accounts")
    with engine.begin() as db:
        row = find(db, user_id)
        status = "inactive" if row.status == "active" else "active"
        db.execute(users.update().where(users.c.id == user_id).values(status=status))
        return {"status": status}


@app.delete("/users/{user_id}")
def delete_user(user_id: int, user=Depends(current_user)):
    check_access(user, user_id)
    with engine.begin() as db:
        find(db, user_id)
        db.execute(users.delete().where(users.c.id == user_id))
        return {"message": "User deleted"}
