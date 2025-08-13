import morepath
from utils import hash_password, verify_password, create_token, decode_token
from database import users_db, accounts
from auth import get_current_user
import uuid

class App(morepath.App):
    pass

class SignupModel:
    pass

@App.path(path='signup')
class SignupModel:
    pass

@App.json(model=SignupModel, path='signup', request_method='POST')
def signup_post(self, request):
    data = request.json
    username = data.get("username")
    password = data.get("password")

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


class LoginModel:
    pass

@App.path(path='login')
class LoginModel:
    pass

@App.json(model=LoginModel, path='login', request_method='POST')
def login_post(self, request):
    data = request.json
    username = data.get("username")
    password = data.get("password")
    user = users_db.get(username)

    if not user or not verify_password(password, user["hashed_password"]):
        return {"error": "Invalid credentials"}

    token = create_token({"sub": username})
    return {"access_token": token, "token_type": "bearer"}


class BalanceModel:
    pass

@App.path(path='balance')
class BalanceModel:
    pass

@App.json(model=BalanceModel, path='balance', request_method='GET')
def balance_get(self, request):
    user = get_current_user(request)
    return {"user_id": user["id"], "balance": accounts[user["id"]]}


def main():
    return App() 

if __name__ == '__main__':
    import waitress
    print("🌐 Running Morepath API at http://127.0.0.1:5000")
    waitress.serve(main(), host='127.0.0.1', port=5000)
