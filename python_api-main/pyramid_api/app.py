from wsgiref.simple_server import make_server
from pyramid.config import Configurator
from pyramid.response import Response
from pyramid.view import view_config
from utils import hash_password, verify_password, create_token
from auth import get_current_user
from database import users_db, accounts
import uuid

@view_config(route_name='signup', renderer='json', request_method='POST')
def signup(request):
    data = request.json_body
    username = data.get("username")
    password = data.get("password")
    if username in users_db:
        return Response(json_body={"error": "Username already exists"}, status=400)

    user_id = str(uuid.uuid4())
    users_db[username] = {
        "username": username,
        "hashed_password": hash_password(password),
        "id": user_id
    }
    accounts[user_id] = 0.0
    return {"message": "User created", "user_id": user_id}

@view_config(route_name='login', renderer='json', request_method='POST')
def login(request):
    username = request.POST.get("username")
    password = request.POST.get("password")
    user = users_db.get(username)
    if not user or not verify_password(password, user["hashed_password"]):
        return Response(json_body={"error": "Invalid credentials"}, status=401)

    token = create_token({"sub": username})
    return {"access_token": token, "token_type": "bearer"}

@view_config(route_name='deposit', renderer='json', request_method='POST')
def deposit(request):
    user = get_current_user(request)
    data = request.json_body
    amount = data.get("amount")
    if amount <= 0:
        return Response(json_body={"error": "Amount must be positive"}, status=400)

    accounts[user["id"]] += amount
    return {"message": "Deposited", "balance": accounts[user["id"]]}

@view_config(route_name='withdraw', renderer='json', request_method='POST')
def withdraw(request):
    user = get_current_user(request)
    data = request.json_body
    amount = data.get("amount")
    if amount <= 0 or amount > accounts[user["id"]]:
        return Response(json_body={"error": "Invalid amount or insufficient funds"}, status=400)

    accounts[user["id"]] -= amount
    return {"message": "Withdrawn", "balance": accounts[user["id"]]}

@view_config(route_name='balance', renderer='json', request_method='GET')
def balance(request):
    user = get_current_user(request)
    return {"user_id": user["id"], "balance": accounts[user["id"]]}

def main():
    with Configurator() as config:
        config.add_route('signup', '/signup')
        config.add_route('login', '/login')
        config.add_route('deposit', '/deposit')
        config.add_route('withdraw', '/withdraw')
        config.add_route('balance', '/balance')
        config.scan()
        app = config.make_wsgi_app()
    return app

if __name__ == '__main__':
    app = main()
    print("🔁 Running on http://127.0.0.1:8000 ...")
    server = make_server('127.0.0.1', 8000, app)
    server.serve_forever()
