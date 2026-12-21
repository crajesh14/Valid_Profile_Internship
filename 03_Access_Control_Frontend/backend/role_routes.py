"""Role management endpoints. Permission names come from the seeded catalog."""
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field, StringConstraints
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from auth import current_user, require_permission
from database import engine, users, roles, permissions, role_permissions, refresh_tokens
from schemas import Input

router = APIRouter(tags=["Roles and permissions"])
admin = Depends(require_permission("manage_roles"))
BUILTINS = {"admin", "user"}
RoleName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1,
                     max_length=50, pattern=r"^[A-Za-z][A-Za-z0-9 _-]*$")]


class PermissionSet(Input):
    permissions: list[str] = Field(max_length=64)


class NewRole(PermissionSet):
    name: RoleName
    description: str = Field(default="", max_length=255)


class Assignment(Input):
    role_id: int = Field(gt=0, strict=True)


def role_row(db, rid):
    row = db.execute(select(roles.c.id, roles.c.name, roles.c.description)
                     .where(roles.c.id == rid).with_for_update()).first()
    if row is None:
        raise HTTPException(404, "Role not found")
    return row


def editable(row):
    if row.name.casefold() in BUILTINS:
        raise HTTPException(403, "Admin and User are protected default roles")


def permission_names(db, rid):
    query = select(permissions.c.name).select_from(
        role_permissions.join(permissions, permissions.c.id == role_permissions.c.permission_id)
    ).where(role_permissions.c.role_id == rid).order_by(permissions.c.name)
    return list(db.execute(query).scalars())


def describe(db, row):
    return {**dict(row._mapping), "permissions": permission_names(db, row.id),
            "protected": row.name.casefold() in BUILTINS}


def replace_links(db, rid, names):
    chosen = set(names)
    if "manage_roles" in chosen:
        raise HTTPException(403, "Only Admin may manage roles")
    catalog = {p.name: p.id for p in db.execute(select(permissions.c.name, permissions.c.id))}
    if chosen.difference(catalog):
        raise HTTPException(422, "Unknown permission. Use the names from GET /permissions.")
    db.execute(role_permissions.delete().where(role_permissions.c.role_id == rid))
    if chosen:
        db.execute(role_permissions.insert(), [
            {"role_id": rid, "permission_id": catalog[name]} for name in sorted(chosen)
        ])


@router.get("/me/permissions")
def my_permissions(actor=Depends(current_user)):
    # The frontend can build the menu even for a custom role without profile access.
    with engine.connect() as db:
        return {"role": actor.role, "permissions": permission_names(db, actor.role_id)}


@router.get("/permissions")
def catalog(actor=admin):
    with engine.connect() as db:
        return [dict(p) for p in db.execute(select(permissions).order_by(permissions.c.id)).mappings()]


@router.get("/roles")
def list_roles(actor=admin):
    with engine.connect() as db:
        rows = db.execute(select(roles.c.id, roles.c.name, roles.c.description)
                          .order_by(roles.c.id)).all()
        return [describe(db, row) for row in rows]


@router.post("/roles", status_code=201)
def create_role(body: NewRole, actor=admin):
    try:
        with engine.begin() as db:
            if db.execute(select(roles.c.id).where(func.lower(roles.c.name) == body.name.lower())).first():
                raise HTTPException(409, "Role name already exists")
            rid = db.execute(roles.insert().values(name=body.name, description=body.description)
                             ).inserted_primary_key[0]
            replace_links(db, rid, body.permissions)
            return describe(db, role_row(db, rid))
    except IntegrityError:
        raise HTTPException(409, "Could not create role. Check for a duplicate name.")


@router.put("/roles/{role_id}/permissions")
def update_permissions(role_id: int, body: PermissionSet, actor=admin):
    with engine.begin() as db:
        row = role_row(db, role_id)
        editable(row)
        replace_links(db, row.id, body.permissions)
        return describe(db, row)


@router.delete("/roles/{role_id}")
def delete_role(role_id: int, actor=admin):
    with engine.begin() as db:
        row = role_row(db, role_id)
        editable(row)
        if db.execute(select(users.c.id).where(users.c.role_id == role_id).limit(1)).first():
            raise HTTPException(409, "Reassign users before deleting this role")
        db.execute(role_permissions.delete().where(role_permissions.c.role_id == role_id))
        db.execute(roles.delete().where(roles.c.id == role_id))
        return {"message": "Role deleted", "id": role_id}


@router.put("/users/{user_id}/role")
def assign_role(user_id: int, body: Assignment, actor=admin):
    if user_id == actor.id:
        raise HTTPException(403, "You cannot change your own role")
    with engine.begin() as db:
        role = role_row(db, body.role_id)
        target = db.execute(select(users.c.role_id).where(users.c.id == user_id)
                            .with_for_update()).first()
        if target is None:
            raise HTTPException(404, "User not found")
        changed = target.role_id != role.id
        if changed:
            db.execute(users.update().where(users.c.id == user_id).values(role_id=role.id))
            db.execute(refresh_tokens.delete().where(refresh_tokens.c.user_id == user_id))
        return {"user_id": user_id, "role_id": role.id, "role": role.name,
                "login_required": changed}
