from fastapi import FastAPI, Query, Path

from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from database import get_connection
from schemas import UserCreate, UserUpdate, UserStatus
from hashing import hash_password

import mysql.connector

app = FastAPI()

@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):

    errors = []

    for error in exc.errors():
        errors.append({
            "field": error["loc"][-1],
            "message": error["msg"]
        })

    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "message": "Validation failed",
            "data": errors
        }
    )

@app.post("/users", status_code=201)
def create_user(user: UserCreate):

    connection = None
    cursor = None

    try:
        connection = get_connection()

        cursor = connection.cursor()

        hashed_password = hash_password(user.password)

        query = """
        INSERT INTO users
        (first_name, last_name, email, phone_number, password)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            user.first_name,
            user.last_name,
            user.email,
            user.phone_number,
            hashed_password
        )

        cursor.execute(query, values)

        user_id = cursor.lastrowid

        connection.commit()

        return {
            "success": True,
            "message": "User created successfully",
            "data": {
                "id": user_id,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "email": user.email,
                "phone_number": user.phone_number
            }
        }

    except mysql.connector.Error as error:

        if connection:
            connection.rollback()

        if error.errno == 1062:
            return JSONResponse(
                status_code=409,
                content={
                    "success": False,
                    "message": "Email already exists",
                    "data": None
                }
            )

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Database operation failed",
                "data": None
            }
        )

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()

@app.get("/")
def home():
    return {"message": "Welcome to User Management API"}


@app.get("/about")
def about():
    return {
        "name": "Rajesh",
        "role": "Backend Dev",
        "company": "Valid Profile"
    }

@app.get("/users")
def get_all_users(
    page: int = Query(default=1, ge=1, le=1000000),
    limit: int = Query(default=10, ge=1, le=100),
    search: str = Query(default="", max_length=255)
):

    connection = None
    cursor = None

    try:
        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        offset = (page - 1) * limit

        search_value = f"%{search.strip()}%"

        count_query = """
        SELECT COUNT(*) AS total
        FROM users
        WHERE deleted_at IS NULL
        AND (
             first_name LIKE %s
             OR last_name LIKE %s
             OR email LIKE %s
        )
        """

        cursor.execute(
            count_query,
            (search_value, search_value, search_value)
        )

        total_users = cursor.fetchone()["total"]

        query = """
        SELECT id, first_name, last_name, email,
               phone_number, role, status,
               created_at, updated_at
        FROM users
        WHERE deleted_at IS NULL
        AND (
            first_name LIKE %s
            OR last_name LIKE %s
            OR email LIKE %s
        )
        ORDER BY id
        LIMIT %s OFFSET %s
        """

        cursor.execute(
            query,
            (
                search_value,
                search_value,
                search_value,
                limit,
                offset
            )
        )

        users = cursor.fetchall()

        total_pages = (total_users + limit - 1) // limit

        return {
            "success": True,
            "message": "Users retrieved successfully",
            "data": {
                "page": page,
                "limit": limit,
                "total_users": total_users,
                "total_pages": total_pages,
                "users": users
            }
        }

    except mysql.connector.Error:

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Database operation failed",
                "data": None
            }
        )

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()

@app.get("/users/{user_id}")
def get_user_by_id(user_id: int = Path(ge=1)):

    connection = None
    cursor = None

    try:
        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        query = """
        SELECT id, first_name, last_name, email,
               phone_number, role, status,
               created_at, updated_at
        FROM users
        WHERE id = %s AND deleted_at IS NULL
        """

        cursor.execute(query, (user_id,))

        user = cursor.fetchone()

        if user is None:
            return JSONResponse(
                status_code=404,
                content={
                    "success": False,
                    "message": "User not found",
                    "data": None
                }
            )

        return {
            "success": True,
            "message": "User retrieved successfully",
            "data": user
        }

    except mysql.connector.Error:

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Database operation failed",
                "data": None
            }
        )

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()

@app.put("/users/{user_id}")
def update_user(
    user: UserUpdate,
    user_id: int = Path(ge=1)
):

    connection = None
    cursor = None

    try:
        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id FROM users
            WHERE id = %s AND deleted_at IS NULL
            FOR UPDATE
            """,
            (user_id,)
)

        existing_user = cursor.fetchone()

        if existing_user is None:
            return JSONResponse(
                status_code=404,
                content={
                    "success": False,
                    "message": "User not found",
                    "data": None
                }
            )

        query = """
        UPDATE users
        SET first_name = %s,
            last_name = %s,
            email = %s,
            phone_number = %s
        WHERE id = %s
        """

        values = (
            user.first_name,
            user.last_name,
            user.email,
            user.phone_number,
            user_id
        )

        cursor.execute(query, values)

        connection.commit()

        return {
            "success": True,
            "message": "User updated successfully",
            "data": {
                "id": user_id,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "email": user.email,
                "phone_number": user.phone_number
            }
        }

    except mysql.connector.Error as error:

        if connection:
            connection.rollback()

        if error.errno == 1062:
            return JSONResponse(
                status_code=409,
                content={
                    "success": False,
                    "message": "Email already exists",
                    "data": None
                }
            )

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Database operation failed",
                "data": None
            }
        )

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()

@app.patch("/users/{user_id}/status")
def update_user_status(
    user: UserStatus,
    user_id: int = Path(ge=1)
):

    connection = None
    cursor = None

    try:
        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id FROM users
            WHERE id = %s AND deleted_at IS NULL
            FOR UPDATE
            """,
            (user_id,)
        )

        existing_user = cursor.fetchone()

        if existing_user is None:
            connection.rollback()

            return JSONResponse(
                status_code=404,
                content={
                    "success": False,
                    "message": "User not found",
                    "data": None
                }
            )

        query = """
        UPDATE users
        SET status = %s
       WHERE id = %s AND deleted_at IS NULL
        """

        values = (user.status, user_id)

        cursor.execute(query, values)

        connection.commit()

        return {
            "success": True,
            "message": "User status updated successfully",
            "data": {
                "id": user_id,
                "status": user.status
            }
        }

    except mysql.connector.Error:

        if connection:
            connection.rollback()

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Database operation failed",
                "data": None
            }
        )

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()

@app.delete("/users/{user_id}")
def delete_user(user_id: int = Path(ge=1)):

    connection = None
    cursor = None

    try:
        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        query = """
        UPDATE users
        SET deleted_at = CURRENT_TIMESTAMP
        WHERE id = %s AND deleted_at IS NULL
        """

        cursor.execute(query, (user_id,))

        if cursor.rowcount == 0:
            connection.rollback()

            return JSONResponse(
                status_code=404,
                content={
                    "success": False,
                    "message": "User not found",
                    "data": None
                }
            )

        connection.commit()

        return {
            "success": True,
            "message": "User deleted successfully",
            "data": {
                "id": user_id
            }
        }

    except mysql.connector.Error:

        if connection:
            connection.rollback()

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Database operation failed",
                "data": None
            }
        )

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()