import secrets
from pathlib import Path

env_file = Path(__file__).resolve().parent / ".env"

if env_file.exists():
    print("Existing .env file found. Keeping it unchanged.")

else:
    access_secret_key = secrets.token_hex(32)
    refresh_secret_key = secrets.token_hex(32)

    with env_file.open("x", encoding="utf-8") as file:
        file.write(f"SECRET_KEY={access_secret_key}\n")
        file.write(f"REFRESH_SECRET_KEY={refresh_secret_key}\n")
        file.write("ALGORITHM=HS256\n")
        file.write("EXPIRE_MINUTES=30\n")
        file.write("REFRESH_TOKEN_EXPIRE_DAYS=7\n")
        file.write("\n")
        file.write("DB_TYPE=mysql\n")
        file.write("DB_HOST=localhost\n")
        file.write("DB_PORT=3306\n")
        file.write("DB_USER=root\n")
        file.write("DB_PASSWORD=''\n")
        file.write("DB_NAME=access_control\n")

    print(".env file created successfully")
    print("Access token secret key generated")
    print("Refresh token secret key generated")