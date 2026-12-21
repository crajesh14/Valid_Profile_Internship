"""Permission-checked user management for Module 2."""
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from database import engine, users, roles, refresh_tokens
from schemas import Input, Profile, Register
from auth import passwords, require_permission

router = APIRouter(prefix="/users", tags=["User management"])


class StatusChange(Input):
    status: Literal["active", "inactive"]


def read_user(db, uid, lock=False):
    query = select(users.c.id, users.c.first_name, users.c.last_name, users.c.email,
                   users.c.phone_number, users.c.status, users.c.role_id,
                   roles.c.name.label("role")).select_from(
        users.join(roles, users.c.role_id == roles.c.id)).where(users.c.id == uid)
    row = db.execute(query.with_for_update() if lock else query).mappings().first()
    if row is None:
        raise HTTPException(404, "User not found")
    return dict(row)


def editable(db, uid, actor):
    target = read_user(db, uid, lock=True)
    if actor.id == uid:
        raise HTTPException(403, "Use My Profile for your own details. Self-disable and self-delete are blocked.")
    if target["role"] == "Admin" and actor.role != "Admin":
        raise HTTPException(403, "Only an Admin can manage another Admin")
    return target


@router.post("", status_code=201)
def create_user(body: Register, actor=Depends(require_permission("create_user"))):
    # Role assignment is a separate admin-only action.
    hashed = passwords.hash(body.password.get_secret_value())
    with engine.begin() as db:
        rid = db.execute(select(roles.c.id).where(roles.c.name == "User")).scalar_one()
        result = db.execute(users.insert().values(
            first_name=body.first_name, last_name=body.last_name, email=body.email.lower(),
            phone_number=body.phone_number, password=hashed, role_id=rid, status="active"))
        return read_user(db, result.inserted_primary_key[0])


@router.get("/{user_id}")
def get_user(user_id: int, actor=Depends(require_permission("view_all_users"))):
    with engine.connect() as db:
        return read_user(db, user_id)


@router.put("/{user_id}")
def edit_user(user_id: int, body: Profile, actor=Depends(require_permission("update_any_user"))):
    with engine.begin() as db:
        editable(db, user_id, actor)
        values = body.model_dump()
        values["email"] = body.email.lower()
        db.execute(users.update().where(users.c.id == user_id).values(**values))
        return read_user(db, user_id)


@router.patch("/{user_id}/status")
def set_status(user_id: int, body: StatusChange, actor=Depends(require_permission("change_user_status"))):
    with engine.begin() as db:
        editable(db, user_id, actor)
        db.execute(users.update().where(users.c.id == user_id).values(status=body.status))
        if body.status == "inactive":
            db.execute(refresh_tokens.delete().where(refresh_tokens.c.user_id == user_id))
        return read_user(db, user_id)


@router.delete("/{user_id}")
def delete_user(user_id: int, actor=Depends(require_permission("delete_user"))):
    with engine.begin() as db:
        editable(db, user_id, actor)
        db.execute(refresh_tokens.delete().where(refresh_tokens.c.user_id == user_id))
        db.execute(users.delete().where(users.c.id == user_id))
        return {"message": "User deleted", "id": user_id}
