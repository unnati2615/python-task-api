from tg import TGController, expose, request, AppConfig
from wsgiref.simple_server import make_server
from database import users_db, accounts
from utils import hash_password, verify_password, create_token
from auth import get_current_user
import uuid
import json

class RootController(TGController):

    @expose('json')
    def signup(self, **kw):
        try:
            data = json.loads(request.body.decode('utf-8'))
            username = data.get("username")
            password = data.get("password")
        except:
            return {"error": "Invalid JSON input"}

        if not username or not password:
            return {"error": "Username and password required"}

        if username in users_db:
            return {"error": "Username already exists"}

        user_id = str(uuid.uuid4())
        users_db[username] = {
            "username": username,
            "hashed_password": hash_password(password),
            "id": user_id
        }
        accounts[user_id] = 0.0
        return {"message": "User created", "user_id": user_id}

    @expose('json')
    def login(self, **kw):
        try:
            data = json.loads(request.body.decode('utf-8'))
            username = data.get("username")
            password = data.get("password")
        except:
            return {"error": "Invalid JSON input"}

        user = users_db.get(username)
        if not user or not verify_password(password, user["hashed_password"]):
            return {"error": "Invalid credentials"}

        token = create_token({"sub": username})
        return {"access_token": token, "token_type": "bearer"}

    @expose('json')
    def deposit(self, **kw):
        user = get_current_user()
        try:
            data = json.loads(request.body.decode('utf-8'))
            amount = float(data.get("amount", 0))
        except:
            return {"error": "Invalid input"}

        if amount <= 0:
            return {"error": "Amount must be positive"}

        accounts[user["id"]] += amount
        return {"message": "Deposited", "balance": accounts[user["id"]]}

    @expose('json')
    def withdraw(self, **kw):
        user = get_current_user()
        try:
            data = json.loads(request.body.decode('utf-8'))
            amount = float(data.get("amount", 0))
        except:
            return {"error": "Invalid input"}

        if amount <= 0 or amount > accounts[user["id"]]:
            return {"error": "Invalid amount or insufficient funds"}

        accounts[user["id"]] -= amount
        return {"message": "Withdrawn", "balance": accounts[user["id"]]}

    @expose('json')
    def balance(self):
        user = get_current_user()
        return {"user_id": user["id"], "balance": accounts[user["id"]]}

def main():
    config = AppConfig(minimal=True)
    config['root_controller'] = RootController()
    app = config.make_wsgi_app()
    return app

if __name__ == '__main__':
    app = main()
    print("🌐 Running TurboGears API at http://127.0.0.1:8000")
    make_server('127.0.0.1', 8000, app).serve_forever()
