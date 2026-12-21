"""Live localhost check. Creates and deletes one randomly named demo account."""
from getpass import getpass
import secrets
import httpx


def run(client, email, password):
    count = 0
    def call(method, path, code, token=None, body=None):
        nonlocal count
        headers = {"Authorization": "Bearer " + token} if token else {}
        response = client.request(method, path, headers=headers, json=body)
        if response.status_code != code:
            raise RuntimeError(f"{method} {path}: expected {code}, got {response.status_code}")
        count += 1
        print("PASS", count, method, path, code)
        return response.json()

    session = call("POST", "/login", 200, body={"email": email, "password": password})
    admin = session["access_token"]
    uid = None
    try:
        me = call("GET", "/users/me", 200, admin)
        if me["role"] != "Admin":
            raise RuntimeError("Log in with your Admin account.")
        profile = dict(first_name="Demo", last_name="Account", phone_number="9000000000",
                       email="admincheck"+secrets.token_hex(8)+"@example.com")
        login = dict(email=profile["email"], password=secrets.token_hex(16))
        demo = call("POST", "/users", 201, admin, {**profile, **login})
        if demo["email"] != login["email"] or demo["role"] != "User" or "password" in demo:
            raise RuntimeError("Unexpected new account response")
        uid = demo["id"]
        print("Temporary account ID:", uid)
        path = f"/users/{uid}"
        found = call("GET", "/users?search="+login["email"], 200, admin)
        if [u["id"] for u in found] != [uid]:
            raise RuntimeError("Search did not return the expected account")
        call("GET", path, 200, admin)
        user = call("POST", "/login", 200, body=login)
        token = user["access_token"]
        call("GET", "/users", 403, token)
        call("POST", "/users", 403, token, {**profile, **login})
        call("PUT", path, 403, token, profile)
        call("PATCH", path+"/status", 403, token, {"status":"inactive"})
        call("DELETE", path, 403, token)
        updated = call("PUT", path, 200, admin, {**profile, "first_name":"Edited"})
        if updated["first_name"] != "Edited":
            raise RuntimeError("Edit was not saved")
        call("PATCH", path+"/status", 200, admin, {"status":"inactive"})
        call("GET", "/users/me", 401, token)
        call("POST", "/login", 401, body=login)
        call("PATCH", path+"/status", 200, admin, {"status":"active"})
        call("POST", "/refresh", 401, body={"refresh_token":user["refresh_token"]})
        call("DELETE", path, 200, admin)
        uid = None
        call("GET", path, 404, admin)
    finally:
        if uid is not None:
            print("Test interrupted. Inspect the temporary account ID:", uid)
        call("POST", "/logout", 200, body={"refresh_token":session["refresh_token"]})
    print(f"All {count} admin API checks passed.")


if __name__ == "__main__":
    with httpx.Client(base_url="http://127.0.0.1:8000", trust_env=False, timeout=15) as client:
        spec = client.get("/openapi.json").json()
        if spec["info"]["title"] != "Valid Profile | Access Control" or "/users/{user_id}/status" not in spec["paths"]:
            raise SystemExit("Start the Step 14 server on port 8000 first.")
        run(client, input("Admin email: ").strip(), getpass("Admin password: "))
