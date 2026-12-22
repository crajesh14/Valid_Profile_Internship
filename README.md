# Valid Profile Internship

This repository contains the projects and technical assignments
I completed during my internship at Valid Profile.

## Intern Details

- Name: Chakali Rajesh
- Role: Backend Development Intern
- Organization: Valid Profile

## Projects

| No. | Project | Technologies | Status |
|-----|---------|--------------|--------|
| 01 | [User Management API](./01_User_API/) | Python, FastAPI, MySQL | Completed |
| 02 | [JWT Authentication API](./02_JWT_API/) | Python, FastAPI, MySQL, PyJWT | Completed |
| 03 | [Access Control and Frontend](./03_Access_Control_Frontend/) | Python, FastAPI, MySQL, HTML, CSS, JavaScript | Completed |
| 04 | [Lead Agent Research](./04_Lead_Agent_Research/) | FLUX, Z-Image, LTX Video, OpusClip | Initial tests complete |

## 01. User Management API

A REST API for managing user information with database integration,
input validation and error handling.

### Features

- User registration
- Retrieve individual users
- Retrieve users with pagination
- Update user information
- Activate and deactivate users
- Password hashing
- Duplicate email validation
- Postman API testing

[View Project](./01_User_API/)

## 02. JWT Authentication API

An authentication system that protects REST APIs using JSON Web Tokens.

### Features

- User registration and login
- Password hashing and verification
- JWT token generation
- Bearer token authentication
- Token expiration handling
- Protected CRUD APIs
- Role-based access control
- Automated API testing
- Postman testing

[View Project](./02_JWT_API/)

## 03. Access Control and Frontend

A full-stack application implementing JWT authentication,
role-based access control and dynamic permission management.

### Features

- User registration and authentication
- Access and refresh token management
- Automatic token renewal
- Logout and refresh token revocation
- Role-Based Access Control (RBAC)
- Custom role creation and permission assignment
- Admin dashboard
- User management and search
- Profile management
- Responsive frontend
- Automated API testing
- 40 Postman requests with 48 successful test assertions

### Technology Stack

- Backend: Python, FastAPI
- Frontend: HTML, CSS, JavaScript
- Database: MySQL
- Authentication: PyJWT
- ORM: SQLAlchemy
- Testing: Postman and Swagger UI

[View Project](./03_Access_Control_Frontend/)

## 04. Lead Agent Research

The team compared image prompts, tested two ways to create video, and reviewed a vertical clip from a longer presentation. The WAN comparison is pending.

[Research notes](./04_Lead_Agent_Research/) and [combined review](./04_Lead_Agent_Research/04_Research_Report/Lead_Agent_Research_Review_v2.pdf)

## Technologies and Tools

- Python
- FastAPI
- MySQL
- SQLAlchemy
- PyJWT
- Pydantic
- Passlib
- Uvicorn
- Postman
- Swagger UI
- Git and GitHub

## Getting Started

Projects 01–03 include source code, dependencies and Postman collections. Project 04 contains media samples and research reports.

Follow the README in each project folder. Run one API at a time when using the default port 8000.

## Security

Database credentials and JWT secret keys are managed through
local environment variables and excluded from version control.

## Author

Chakali Rajesh

GitHub: https://github.com/crajesh14
