from flask import Flask, request, jsonify
from passlib.context import CryptContext
import jwt
import uuid
from datetime import datetime, timedelta
from functools import wraps
from dotenv import load_dotenv
load_dotenv()
import os

ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))



app = Flask(__name__)
SECRET_KEY = os.getenv("SECRET_KEY", "fallback-secret")
ALGORITHM = 'HS256'

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

users_db = {}  # username -> {hashed_password, id}
accounts = {}  # user_id -> balance

def create_token(data, expires_delta=None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=30))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token:
            return jsonify({"detail": "Token missing"}), 401
        try:
            token = token.split(" ")[1]  # Bearer <token>
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user = users_db.get(payload["sub"])
            if not user:
                return jsonify({"detail": "Invalid token"}), 401
            return f(user, *args, **kwargs)
        except jwt.ExpiredSignatureError:
            return jsonify({"detail": "Token expired"}), 401
        except:
            return jsonify({"detail": "Invalid token"}), 401
    return decorated

@app.post("/signup")
def signup():
    data = request.json
    username = data["username"]
    password = data["password"]
    if username in users_db:
        return jsonify({"detail": "Username already exists"}), 400
    user_id = str(uuid.uuid4())
    users_db[username] = {"hashed_password": pwd_context.hash(password), "id": user_id}
    accounts[user_id] = 0.0
    return jsonify({"message": "User created", "user_id": user_id})

@app.post("/login")
def login():
    data = request.form
    username = data["username"]
    password = data["password"]
    user = users_db.get(username)
    if not user or not pwd_context.verify(password, user["hashed_password"]):
        return jsonify({"detail": "Invalid username or password"}), 401
    token = create_token({"sub": username})
    return jsonify({"access_token": token, "token_type": "bearer"})

@app.post("/deposit")
@token_required
def deposit(current_user):
    data = request.json
    amount = data["amount"]
    if amount <= 0:
        return jsonify({"detail": "Amount must be positive"}), 400
    accounts[current_user["id"]] += amount
    return jsonify({"message": "Deposited", "balance": accounts[current_user["id"]]})

@app.post("/withdraw")
@token_required
def withdraw(current_user):
    data = request.json
    amount = data["amount"]
    if amount <= 0:
        return jsonify({"detail": "Amount must be positive"}), 400
    if amount > accounts[current_user["id"]]:
        return jsonify({"detail": "Insufficient balance"}), 400
    accounts[current_user["id"]] -= amount
    return jsonify({"message": "Withdrawn", "balance": accounts[current_user["id"]]})

@app.get("/balance")
@token_required
def balance(current_user):
    return jsonify({"user_id": current_user["id"], "balance": accounts[current_user["id"]]})

if __name__ == "__main__":
    app.run(debug=True)
