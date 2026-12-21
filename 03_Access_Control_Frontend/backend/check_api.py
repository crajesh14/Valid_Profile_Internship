"""Run in a second terminal while Project 03 is running on localhost:8000.
Creates one random, ordinary demo account. Never prints credentials or tokens.
"""
import secrets
import httpx


def run(client):
    def check(method, path, expected, data=None, token=None):
        headers = {"Authorization": "Bearer " + token} if token else {}
        response = client.request(method, path, json=data, headers=headers)
        if response.status_code != expected:
            raise RuntimeError(f"{method} {path}: expected {expected}, received {response.status_code}")
        print("PASS", method, path, expected)
        return response.json()

    credentials = {"email": f"demo-{secrets.token_hex(6)}@example.com",
                   "password": secrets.token_hex(16)}
    profile = {"first_name": "Demo", "last_name": "Account",
               "phone_number": "9000000000", "email": credentials["email"]}
    body = {**profile, **credentials}
    check("POST", "/register", 422, {**body, "role_id": 1})
    uid = check("POST", "/register", 201, body)["id"]
    print("Demo user ID:", uid)
    check("POST", "/register", 409, body)
    check("POST", "/login", 401, {**credentials, "password": "incorrect"})
    pair = check("POST", "/login", 200, credentials)
    access = pair["access_token"]
    session = {"refresh_token": pair["refresh_token"]}
    check("GET", "/users/me", 401)
    me = check("GET", "/users/me", 200, token=access)
    if me["id"] != uid or me["role"] != "User" or "password" in me:
        raise RuntimeError("Unexpected profile fields or role")
    check("GET", "/users", 403, token=access)
    check("PUT", "/users/me", 200, {**profile, "first_name": "Updated"}, access)
    check("POST", "/refresh", 401, {"refresh_token": access})
    new = check("POST", "/refresh", 200, session)["access_token"]
    if new == access or check("GET", "/users/me", 200, token=new)["first_name"] != "Updated":
        raise RuntimeError("Refresh or profile update failed")
    check("POST", "/logout", 200, session)
    check("POST", "/refresh", 401, session)
    print("All 14 API checks passed.")


if __name__ == "__main__":
    with httpx.Client(base_url="http://127.0.0.1:8000", timeout=15, trust_env=False) as client:
        if client.get("/openapi.json").json()["info"]["title"] != "Valid Profile | Access Control":
            raise SystemExit("Start the Project 03 server on port 8000 first.")
        run(client)
