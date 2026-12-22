# User Management REST API

A backend application developed using Python, FastAPI and MySQL
as part of my backend internship assignment at Valid Profile.

The application provides RESTful APIs for managing users with
input validation, password hashing, pagination, search and
soft deletion.

## Features

- Create and manage users
- Retrieve users with pagination and search
- Retrieve individual user details
- Update user profiles
- Activate and deactivate users
- Soft delete users
- Prevent duplicate email registration
- Password hashing using Argon2
- Input validation using Pydantic
- Consistent JSON responses
- Automated API testing using Postman
- Interactive Swagger documentation

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| FastAPI | Backend framework |
| MySQL | Relational database |
| Pydantic | Input validation |
| Argon2 | Password hashing |
| Uvicorn | ASGI server |
| Postman | API testing |
| Git and GitHub | Version control |

## Project Structure

| File | Description |
|---|---|
| main.py | API endpoints and error handling |
| database.py | MySQL database connection |
| schemas.py | Pydantic validation models |
| hashing.py | Password hashing and verification |
| schema.sql | Database and table creation |
| requirements.txt | Python dependencies |
| .env.example | Environment configuration template |
| .gitignore | Git exclusion rules |
| User Management CRUD APIs.postman_collection.json | Postman collection |

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/crajesh14/Valid_Profile_Internship.git
cd Valid_Profile_Internship/01_User_API
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows Command Prompt.

```cmd
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Open MySQL Workbench and execute the SQL statements
provided in schema.sql.

This creates the user_api database and users table.

### 5. Configure environment variables

Create a .env file using .env.example as a template.

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=user_api
```

Replace the placeholder with your own MySQL credentials.

### 6. Start the application

```bash
python -m uvicorn main:app --reload
```

### 7. Access API documentation

- Application — http://127.0.0.1:8000
- Swagger UI — http://127.0.0.1:8000/docs
- ReDoc — http://127.0.0.1:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /users | Create a user |
| GET | /users | Retrieve all users |
| GET | /users/{user_id} | Retrieve a user by ID |
| PUT | /users/{user_id} | Update user details |
| PATCH | /users/{user_id}/status | Update user status |
| DELETE | /users/{user_id} | Soft delete a user |

## Sample Request

### POST /users

```json
{
    "first_name": "Kiran",
    "last_name": "Kumar",
    "email": "kiran@example.com",
    "phone_number": "9876543210",
    "password": "Example@123"
}
```

### Sample Response — 201 Created

```json
{
    "success": true,
    "message": "User created successfully",
    "data": {
        "id": 1,
        "first_name": "Kiran",
        "last_name": "Kumar",
        "email": "kiran@example.com",
        "phone_number": "9876543210"
    }
}
```

## Pagination and Search

```http
GET /users?page=1&limit=10
GET /users?search=Kiran
GET /users?page=1&limit=5&search=Kiran
```

## HTTP Status Codes

| Code | Description |
|---|---|
| 200 | Successful request |
| 201 | User created successfully |
| 400 | Invalid input |
| 404 | User not found |
| 409 | Duplicate email |
| 500 | Internal server error |

## Security and Validation

- Passwords are hashed using Argon2.
- Passwords are excluded from API responses.
- Parameterized SQL queries are used.
- Database credentials are stored in environment variables.
- Duplicate emails are prevented using a UNIQUE constraint.
- Deleted users are excluded from normal API operations.

The application is intended for local development and testing.
Authentication and authorization are outside the current scope.

## API Testing

Import the included Postman collection and run all requests
in numerical order while the backend server is running.

The collection uses dynamically generated email addresses
and user IDs for automated testing.

### Previous Postman results

Repeat the collection against a fresh database after changing validation or setup.

| Metric | Result |
|---|---:|
| API Requests | 15 |
| Automated Tests | 41 |
| Passed | 41 |
| Failed | 0 |
| Pass Rate | 100% |

## Author

**Chakali Rajesh**

Backend Internship Assignment — Valid Profile

GitHub: https://github.com/crajesh14