from bottle import Bottle, run, request, response
from utils import hash_password, verify_password, create_token
from auth import get_current_user
from database import users_db, accounts
import uuid

app = Bottle()

@app.post("/signup")
def signup():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    if username in users_db:
        response.status = 400
        return {"error": "Username already exists"}
    user_id = str(uuid.uuid4())
    users_db[username] = {
        "username": username,
        "hashed_password": hash_password(password),
        "id": user_id
    }
    accounts[user_id] = 0.0
    return {"message": "User created", "user_id": user_id}

@app.post("/login")
def login():
    username = request.forms.get("username")
    password = request.forms.get("password")
    user = users_db.get(username)
    if not user or not verify_password(password, user["hashed_password"]):
        response.status = 401
        return {"error": "Invalid credentials"}
    token = create_token({"sub": username})
    return {"access_token": token, "token_type": "bearer"}

@app.post("/deposit")
def deposit():
    user = get_current_user()
    data = request.json
    amount = data.get("amount")
    if amount <= 0:
        response.status = 400
        return {"error": "Amount must be positive"}
    accounts[user["id"]] += amount
    return {"message": "Deposited", "balance": accounts[user["id"]]}

@app.post("/withdraw")
def withdraw():
    user = get_current_user()
    data = request.json
    amount = data.get("amount")
    if amount <= 0 or amount > accounts[user["id"]]:
        response.status = 400
        return {"error": "Invalid amount or insufficient funds"}
    accounts[user["id"]] -= amount
    return {"message": "Withdrawn", "balance": accounts[user["id"]]}

@app.get("/balance")
def balance():
    user = get_current_user()
    return {"user_id": user["id"], "balance": accounts[user["id"]]}

if __name__ == "__main__":
    run(app, host="127.0.0.1", port=8000, debug=True, reloader=True)
