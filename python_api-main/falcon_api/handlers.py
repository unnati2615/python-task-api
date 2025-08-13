import uuid
import falcon
import json
from auth import users_db, accounts, hash_password, verify_password, create_token, decode_token

def get_json(req):
    body = req.stream.read()
    return json.loads(body.decode('utf-8'))

def get_user_from_token(req):
    auth_header = req.get_header('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        raise falcon.HTTPUnauthorized(description="Token missing")
    token = auth_header.split(" ")[1]
    payload = decode_token(token)
    username = payload.get("sub")
    user = users_db.get(username)
    if not user:
        raise falcon.HTTPUnauthorized(description="Invalid user")
    return user

class SignupResource:
    def on_post(self, req, resp):
        data = get_json(req)
        username = data["username"]
        password = data["password"]

        if username in users_db:
            raise falcon.HTTPBadRequest(description="Username already exists")
        user_id = str(uuid.uuid4())
        users_db[username] = {
            "username": username,
            "hashed_password": hash_password(password),
            "id": user_id
        }
        accounts[user_id] = 0.0
        resp.media = {"message": "User created", "user_id": user_id}

class LoginResource:
    def on_post(self, req, resp):
        data = req.media
        username = data["username"]
        password = data["password"]

        user = users_db.get(username)
        if not user or not verify_password(password, user["hashed_password"]):
            raise falcon.HTTPUnauthorized(description="Invalid username or password")

        token = create_token({"sub": username})
        resp.media = {"access_token": token, "token_type": "bearer"}

class DepositResource:
    def on_post(self, req, resp):
        user = get_user_from_token(req)
        data = get_json(req)
        amount = data["amount"]
        if amount <= 0:
            raise falcon.HTTPBadRequest(description="Amount must be positive")
        accounts[user["id"]] += amount
        resp.media = {"message": "Deposited", "balance": accounts[user["id"]]}

class WithdrawResource:
    def on_post(self, req, resp):
        user = get_user_from_token(req)
        data = get_json(req)
        amount = data["amount"]
        if amount <= 0:
            raise falcon.HTTPBadRequest(description="Amount must be positive")
        if amount > accounts[user["id"]]:
            raise falcon.HTTPBadRequest(description="Insufficient balance")
        accounts[user["id"]] -= amount
        resp.media = {"message": "Withdrawn", "balance": accounts[user["id"]]}

class BalanceResource:
    def on_get(self, req, resp):
        user = get_user_from_token(req)
        resp.media = {"user_id": user["id"], "balance": accounts[user["id"]]}
