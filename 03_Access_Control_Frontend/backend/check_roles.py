"""Run against Project 03 on localhost. Uses a disposable role and account."""
from getpass import getpass
import secrets
import httpx


def run(client, email, password):
    count = 0

    def call(method, path, expected, token=None, data=None):
        nonlocal count
        headers = {"Authorization": "Bearer " + token} if token else {}
        response = client.request(method, path, json=data, headers=headers)
        if response.status_code != expected:
            raise RuntimeError(f"{method} {path}: expected {expected}, got {response.status_code}")
        count += 1
        print("PASS", count, method, path, expected)
        return response.json()

    admin_session = call("POST", "/login", 200, data={"email":email, "password":password})
    a = admin_session["access_token"]
    tag = secrets.token_hex(7)
    demo = {"email": f"viewer{tag}@example.com", "password": secrets.token_hex(16)}
    spec = {"name": "Viewer-"+tag, "description": "Disposable role check",
            "permissions": ["view_own_profile", "view_all_users"]}
    uid = rid = None
    try:
        me = call("GET", "/users/me", 200, a)
        if me["role"] != "Admin":
            raise RuntimeError("Please use the Admin account")
        defaults = {row["name"]:row["id"] for row in call("GET", "/roles", 200, a)}
        call("GET", "/permissions", 200, a)
        call("GET", "/roles", 401)
        test = call("POST", "/users", 201, a, {**demo, "first_name":"Role",
                    "last_name":"Test", "phone_number":"9000000000"})
        if test["email"] != demo["email"] or test["role"] != "User":
            raise RuntimeError("Unexpected demo account")
        uid = test["id"]
        print("Temporary user ID:", uid)
        path = f"/users/{uid}/role"
        user = call("POST", "/login", 200, data=demo)
        u = user["access_token"]
        call("GET", "/roles", 403, u)
        call("POST", "/roles", 403, u, spec)
        call("PUT", path, 403, u, {"role_id":defaults["Admin"]})
        call("GET", "/users", 403, u)
        created = call("POST", "/roles", 201, a, spec)
        if created["name"] != spec["name"]:
            raise RuntimeError("Unexpected demo role")
        rid = created["id"]
        print("Temporary role ID:", rid)
        resource = f"/roles/{rid}"
        call("POST", "/roles", 409, a, spec)
        call("PUT", resource+"/permissions", 422, a, {"permissions":["unknown"]})
        call("PUT", resource+"/permissions", 403, a, {"permissions":["manage_roles"]})
        call("PUT", path, 200, a, {"role_id":rid})
        call("GET", "/users/me", 401, u)
        call("POST", "/refresh", 401, data={"refresh_token":user["refresh_token"]})
        viewer = call("POST", "/login", 200, data=demo)["access_token"]
        rights = call("GET", "/me/permissions", 200, viewer)
        if rights["role"] != spec["name"] or set(rights["permissions"]) != set(spec["permissions"]):
            raise RuntimeError("Incorrect Viewer permissions")
        call("GET", "/users", 200, viewer)
        call("GET", "/roles", 403, viewer)
        call("DELETE", resource, 409, a)
        call("PUT", resource+"/permissions", 200, a, {"permissions":["view_own_profile"]})
        call("GET", "/users", 403, viewer)
        call("GET", "/users/me", 200, viewer)
        call("PUT", path, 200, a, {"role_id":defaults["User"]})
        call("DELETE", resource, 200, a)
        rid = None
        call("DELETE", f"/users/{uid}", 200, a)
        uid = None
    finally:
        if uid is not None or rid is not None:
            print("Interrupted. Inspect temporary IDs (user, role):", uid, rid)
        call("POST", "/logout", 200, data={"refresh_token":admin_session["refresh_token"]})
    print(f"All {count} role API checks passed.")


if __name__ == "__main__":
    with httpx.Client(base_url="http://127.0.0.1:8000", timeout=15, trust_env=False) as client:
        spec = client.get("/openapi.json").json()
        if spec["info"]["title"] != "Valid Profile | Access Control" or "/roles" not in spec["paths"]:
            raise SystemExit("Start the Step 15 server on port 8000 first.")
        run(client, input("Admin email: ").strip(), getpass("Admin password: "))
