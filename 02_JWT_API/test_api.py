"""Run directly with python test_api.py. Uses a disposable SQLite database."""
import os
import secrets
import tempfile
import json
from pathlib import Path
from fastapi.testclient import TestClient

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        os.environ.update(DB_TYPE="sqlite", SECRET_KEY=secrets.token_hex(32),
                          ALGORITHM="HS256", EXPIRE_MINUTES="30")
        import main, auth, jwt
        client = TestClient(main.app)
        variables = {"email":"demo@example.com","base_url":""}
        def render(s):
            for key, value in variables.items():
                s = s.replace("{{"+key+"}}",str(value))
            return s
        for n, item in enumerate(json.loads((root/"JWT.postman_collection.json").read_text())["item"]):
            req = item["request"]
            if n == 9:
                claims = jwt.decode(variables["token"], auth.key, algorithms=["HS256"])
                assert set(claims) == {"sub","role","exp"}
                claims["exp"] = 1
                variables["token"] = jwt.encode(claims,auth.key,algorithm="HS256")
            headers = {}
            if "auth" in req:
                headers["Authorization"] = "Bearer "+render(req["auth"]["bearer"][0]["value"])
            body = json.loads(render(req.get("body",{}).get("raw","null")))
            r = client.request(req["method"],render(req["url"]),headers=headers,json=body)
            assert r.status_code == [201,401,200,200,401,401,200,200,403,401][n], r.status_code
            if n in (1,4,5,9):
                assert r.json()["detail"] == {1:"Invalid email or password",4:"Token missing",5:"Invalid token",9:"Token expired"}[n]
            if n == 0:
                variables["uid"] = r.json()["id"]
                assert client.post("/register",json=body).status_code == 409
            if n == 2:
                t = variables["token"] = r.json()["access_token"]
                i = t.rindex(".")+1
                variables["changed"] = t[:i]+("A" if t[i]!="A" else "B")+t[i+1:]
            if n == 3:
                assert "password" not in r.json() and r.json()["email"] == variables["email"]
            if n == 7:
                assert r.json()["first_name"] == "Raj"
            print(item["name"], r.status_code)
        h = {"Authorization":"Bearer "+t}
        assert client.get("/users/2",headers=h).status_code == 403
        assert client.delete("/users/1").status_code == 401
        assert client.delete("/users/1",headers=h).status_code == 200
        assert client.get("/users/me",headers=h).status_code == 401
        main.engine.dispose()
        os.chdir(root)
