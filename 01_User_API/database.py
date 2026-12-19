import mysql.connector
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent / ".env"

load_dotenv(env_path, override=True, interpolate=False)


def get_connection():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    return connection


if __name__ == "__main__":
    print("Host:", os.getenv("DB_HOST"))
    print("User:", os.getenv("DB_USER"))
    print("Database:", os.getenv("DB_NAME"))
    print("Password loaded:", bool(os.getenv("DB_PASSWORD")))

    connection = get_connection()

    if connection.is_connected():
        print("Database connected successfully")

    connection.close()