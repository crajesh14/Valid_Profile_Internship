import secrets
from pathlib import Path

try:
    with Path(".env").open("x", encoding="utf8") as f:
        f.write(f"SECRET_KEY={secrets.token_hex(32)}\nALGORITHM=HS256\nEXPIRE_MINUTES=30\n")
        f.write("DB_TYPE=sqlite\nDB_HOST=localhost\nDB_USER=jwt_student\nDB_PASSWORD=''\n")
    print("Created .env. Keep it private.")
except FileExistsError:
    print("Keeping existing .env")
