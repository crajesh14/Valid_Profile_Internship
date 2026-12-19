# JWT Authentication API

A Python backend application implementing JWT-based authentication and protected REST APIs using FastAPI and MySQL.

## Features

- User Registration
- User Login
- Password Hashing
- JWT Token Generation and Verification
- Bearer Token Authentication
- Token Expiration
- Role-Based Access Control
- User CRUD Operations
- Input Validation and Error Handling

## Technologies Used

- Python
- FastAPI
- MySQL
- SQLAlchemy
- PyJWT
- Passlib and bcrypt
- Pydantic
- Postman
- Swagger UI

## API Endpoints

| Method | Endpoint | Access |
|--------|----------|--------|
| POST | /register | Public |
| POST | /login | Public |
| POST | /users | Public |
| GET | /users/me | Protected |
| GET | /users | Protected |
| GET | /users/{user_id} | Protected |
| PUT | /users/{user_id} | Protected |
| PATCH | /users/{user_id}/status | Admin |
| DELETE | /users/{user_id} | Protected |

Regular users can access and modify their own accounts.
Administrators can manage other users.

## Installation

### 1. Create virtual environment

```bash
python -m venv venv
```

### 2. Install dependencies

```cmd
venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Create MySQL database

```sql
CREATE DATABASE IF NOT EXISTS jwt;
```

### 4. Generate environment configuration

```cmd
venv\Scripts\python.exe setup_env.py
```

Update the generated .env file with your MySQL credentials.
Keep the generated secret key private.

```env
ALGORITHM=HS256
EXPIRE_MINUTES=30
DB_TYPE=mysql
DB_HOST=localhost
DB_USER=your_username
DB_PASSWORD='your_password'
```

### 5. Run the application

```cmd
venv\Scripts\python.exe -m uvicorn main:app --reload
```

## API Documentation

Swagger UI: http://127.0.0.1:8000/docs

## Postman Testing

Import JWT.postman_collection.json into Postman.

| Test Scenario | Expected Status |
|---------------|-----------------|
| User Registration | 201 |
| Invalid Password | 401 |
| Successful Login | 200 |
| Protected Profile | 200 |
| Missing Token | 401 |
| Invalid Token | 401 |
| List Users | 200 |
| Update User | 200 |
| Restricted Status Update | 403 |
| Expired Token | 401 |

For expiry testing, set EXPIRE_MINUTES to 1, restart the
server, log in again and wait 65 seconds before testing.
Restore the original configuration afterwards.

## Author

Chakali Rajesh