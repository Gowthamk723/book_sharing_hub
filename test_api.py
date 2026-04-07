import requests

BASE_URL = "http://localhost:8000/api"

# 1. Register User 1 (Owner)
res = requests.post(f"{BASE_URL}/auth/register", json={"name": "O", "email": "o@o.com", "password": "password"})
user_1_login = requests.post(f"{BASE_URL}/auth/login", data={"username": "o@o.com", "password": "password"})
token_1 = user_1_login.json()["access_token"]
headers_1 = {"Authorization": f"Bearer {token_1}"}

# 2. Register User 2 (Borrower)  
res = requests.post(f"{BASE_URL}/auth/register", json={"name": "B", "email": "b@b.com", "password": "password"})
user_2_login = requests.post(f"{BASE_URL}/auth/login", data={"username": "b@b.com", "password": "password"})
token_2 = user_2_login.json()["access_token"]
headers_2 = {"Authorization": f"Bearer {token_2}"}

# 3. Create Book
book = {"title": "Test Book", "author": "Me", "genre": "SciFi"}
res = requests.post(f"{BASE_URL}/books/", json=book, headers=headers_1)
book_id = res.json()["id"]
print("Created Book:", res.status_code, res.json())

# 4. Request Book (As Borrower)
res = requests.patch(f"{BASE_URL}/books/{book_id}/status?new_status=Requested", headers=headers_2)
print("Request Book:", res.status_code, res.text)

# 5. Accept Book (As Owner)
res = requests.patch(f"{BASE_URL}/books/{book_id}/status?new_status=Lent", headers=headers_1)
print("Accept Book:", res.status_code, res.text)

