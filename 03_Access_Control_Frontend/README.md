# Valid Profile · Access Control and Frontend

Module 2 extends the JWT project with refresh sessions, permission checks and a browser interface. The frontend and API run on one FastAPI server. This guide uses Windows CMD from the 03_Access_Control_Frontend directory.

## First setup

Use Python 3.13, a running local MySQL server and a MySQL account with table creation and read/write permissions for the development database. In MySQL Workbench run

```sql
CREATE DATABASE IF NOT EXISTS access_control;
```

In CMD run

```cmd
cd backend
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe setup_env.py
```

Set DB_HOST, DB_PORT, DB_USER, DB_PASSWORD and DB_NAME in backend/.env. Use access_control for DB_NAME. Keep the two generated secret keys distinct and private. EXPIRE_MINUTES defaults to 30 and REFRESH_TOKEN_EXPIRE_DAYS to 7. Keep .env, backups, virtual environments, tokens and populated Postman environments out of Git.

```cmd
venv\Scripts\python.exe test_connection.py
venv\Scripts\python.exe create_admin.py
venv\Scripts\python.exe -m uvicorn portal:app --reload
```

The local bootstrap script seeds the tables and creates the first Admin. Choose an unused email and a private password of 12–128 characters. Password input is hidden. Once set up, only the last command is needed from backend. The server seeds missing defaults on startup.

Open [the website](http://127.0.0.1:8000/app/) or [Swagger](http://127.0.0.1:8000/docs). Opening index.html directly bypasses the server.

## Roles and sessions

- Registration always creates a User. Users can view and edit their own profiles.
- Admins can search, create, update, disable and delete other users and assign roles. The Admin and User roles are protected. Only Admin can manage roles.
- Custom roles receive selected permissions. Permission edits take effect on the next API request. Sign in again after changing a user's assigned role.
- The browser uses sessionStorage for both tokens within one tab. When access expires, the frontend requests a new access token and retries once. Logout removes browser tokens and revokes the stored refresh session. An already issued access token may remain valid until expiry.
- For local development. Use demo data. Avoid showing credentials, authorization headers or response tokens in recordings.

## Postman

1. Keep portal:app running. Import postman/Module2.postman_collection.json in Postman Desktop.
2. Create a local environment with admin_email and admin_password set to the bootstrap account. Keep the values local and mark the password sensitive. Never share or commit the populated environment.
3. Select that environment. Run the whole collection in order for one iteration. Run-scoped variables connect the requests. Running isolated requests will miss values.
4. Expect 40 requests and 48 passing assertions. Expected denials such as 401 or 403 count as passes. The run creates disposable accounts and a Viewer role, then removes them. If interrupted, inspect the demo records and remove only those created by your run. Do not export logs with credentials.

## Browser and recording checklist

1. Sign in as Admin. Show Users and Roles & permissions. Create a demo user. Use a fresh email.
2. Sign out. Sign in as that User. Confirm only Overview and My profile appear. Try /app/#roles and show the denial. The Postman requests for GET /roles and GET /users also show backend 403s for this User role.
3. To demonstrate refresh, stop the server, set EXPIRE_MINUTES=1 locally and restart. Sign in again. Wait 65 seconds without navigating, then click My profile. Look for the session renewal message and the profile loading without a new login. If showing browser Network logs, show only the request list with 401, refresh 200 and retry 200. Hide headers and response bodies.
4. Sign out and show the passing revoked-refresh check in Postman. Restore EXPIRE_MINUTES=30, restart and sign in again. Trim the waiting time from the recording if desired.
