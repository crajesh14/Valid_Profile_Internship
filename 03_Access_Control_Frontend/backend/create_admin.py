"""Create the first Admin locally. Never promote an existing registration."""
from getpass import getpass
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from auth import passwords
from database import engine, roles, users
from schemas import Register
from seed import seed_database


def bootstrap(body):
    hashed = passwords.hash(body.password.get_secret_value())
    with engine.begin() as db:
        rid = db.execute(select(roles.c.id).where(roles.c.name == "Admin").with_for_update()).scalar_one()
        if db.execute(select(users.c.id).where(users.c.role_id == rid)).first():
            return False
        db.execute(users.insert().values(first_name=body.first_name, last_name=body.last_name,
                   email=body.email.lower(), phone_number=body.phone_number,
                   password=hashed, role_id=rid, status="active"))
        return True


if __name__ == "__main__":
    if engine.url.database != "access_control":
        raise SystemExit("Expected DB_NAME=access_control. Check your backend folder.")
    seed_database()
    with engine.connect() as db:
        if db.execute(select(users.c.id).join(roles, roles.c.id == users.c.role_id)
                      .where(roles.c.name == "Admin")).first():
            raise SystemExit("Admin already exists. No changes made.")
    first = input("First name: ").strip()
    last = input("Last name: ").strip()
    email = input("New admin email: ").strip()
    phone = input("Phone number (10 digits): ").strip()
    password = getpass("New admin password (12-128 characters): ")
    if not 12 <= len(password) <= 128 or not password.strip() or password != getpass("Confirm password: "):
        raise SystemExit("Check password length and confirmation. Run again.")
    try:
        account = Register(first_name=first, last_name=last, email=email,
                           phone_number=phone, password=password)
        print("Admin account created successfully." if bootstrap(account)
              else "Admin already exists. No changes made.")
    except ValidationError as exc:
        for error in exc.errors(include_input=False):
            print(error["loc"][0], error["msg"])
        raise SystemExit("Correct the fields and run again.")
    except IntegrityError:
        raise SystemExit("Cannot create account. Use an unused email address.")
