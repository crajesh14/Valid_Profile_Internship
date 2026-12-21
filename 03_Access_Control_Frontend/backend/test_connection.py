import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

connection = None

try:
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    if connection.is_connected():
        print("MySQL connected successfully")

        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")
        database = cursor.fetchone()

        print("Connected database:", database[0])

        cursor.close()

except mysql.connector.Error as error:
    print("Database connection failed:", error)

finally:
    if connection and connection.is_connected():
        connection.close()
        print("Database connection closed")