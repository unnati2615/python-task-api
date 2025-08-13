from utils import decode_token
from database import users_db

def get_current_user(request):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith("Bearer "):
        raise Exception("Missing or invalid token")

    token = auth_header.split(" ")[1]
    payload = decode_token(token)
    username = payload.get("sub")
    if not username or username not in users_db:
        raise Exception("Invalid user in token")
    return users_db[username]
