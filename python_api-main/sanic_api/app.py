from sanic import Sanic
from sanic.response import json
from auth import protected
from utils import hash_password, verify_password, create_token
from database import users_db, accounts

app = Sanic("BankingAPI")

@app.post("/signup")
async def signup(request):
    data = request.json or {}
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return json({"error": "Username and password required"}, status=400)
    if username in users_db:
        return json({"error": "Username already exists"}, status=400)
    users_db[username] = {"username": username, "hashed_password": hash_password(password)}
    user_id = username
    accounts[user_id] = 0.0
    return json({"message": "User created", "user_id": user_id})

@app.post("/login")
async def login(request):
    data = request.json or {}
    username = data.get("username")
    password = data.get("password")
    user = users_db.get(username)
    if not user or not verify_password(password, user["hashed_password"]):
        return json({"error": "Invalid credentials"}, status=401)
    token = create_token({"sub": username})
    return json({"access_token": token, "token_type": "bearer"})

@app.post("/deposit")
@protected
async def deposit(request):
    data = request.json or {}
    amount = data.get("amount", 0)
    try:
        amount = float(amount)
    except:
        return json({"error": "Invalid amount"}, status=400)
    if amount <= 0:
        return json({"error": "Amount must be positive"}, status=400)
    user = request.ctx.user
    accounts[user["username"]] += amount
    return json({"message": "Deposited", "balance": accounts[user["username"]]})

@app.post("/withdraw")
@protected
async def withdraw(request):
    data = request.json or {}
    amount = data.get("amount", 0)
    try:
        amount = float(amount)
    except:
        return json({"error": "Invalid amount"}, status=400)
    user = request.ctx.user
    balance = accounts[user["username"]]
    if amount <= 0 or amount > balance:
        return json({"error": "Insufficient balance"}, status=400)
    accounts[user["username"]] -= amount
    return json({"message": "Withdrawn", "balance": accounts[user["username"]]})

@app.get("/balance")
@protected
async def balance(request):
    user = request.ctx.user
    return json({"user_id": user["username"], "balance": accounts[user["username"]]})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)
