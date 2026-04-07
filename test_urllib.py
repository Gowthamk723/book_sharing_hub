import urllib.request
import urllib.parse
import json

BASE_URL = "http://localhost:8000/api"

def make_req(method, endpoint, data=None, token=None):
    url = f"{BASE_URL}{endpoint}"
    if data is not None:
        body = json.dumps(data).encode('utf-8')
    else:
        body = b"{}"

    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
        
    try:
        with urllib.request.urlopen(req) as response:
            return response.status, json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())

# Register/Login user 1
make_req("POST", "/auth/register", {"name": "User 1", "email": "u1@test.com", "password": "abc"})
status, login_res = make_req("POST", "/auth/login", {"username": "u1@test.com", "password": "abc"}) # oh wait login takes form data

req = urllib.request.Request(f"{BASE_URL}/auth/login", data=urllib.parse.urlencode({"username": "u1@test.com", "password": "abc"}).encode(), method="POST")
with urllib.request.urlopen(req) as response:
    t1 = json.loads(response.read().decode())["access_token"]

# Register/Login user 2
make_req("POST", "/auth/register", {"name": "User 2", "email": "u2@test.com", "password": "abc"})
req = urllib.request.Request(f"{BASE_URL}/auth/login", data=urllib.parse.urlencode({"username": "u2@test.com", "password": "abc"}).encode(), method="POST")
with urllib.request.urlopen(req) as response:
    t2 = json.loads(response.read().decode())["access_token"]

# Create book
st, book = make_req("POST", "/books/", {"title": "Test urllib", "author": "U", "genre": "U"}, token=t1)
book_id = book["id"]

# User 2 Requests it
st, res = make_req("PATCH", f"/books/{book_id}/status?new_status=Requested", token=t2)
print("PATCH RESULT:", st, res)

