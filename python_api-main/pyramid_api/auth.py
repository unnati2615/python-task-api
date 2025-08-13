from pyramid.httpexceptions import HTTPUnauthorized
from pyramid.request import Request
from utils import decode_token
from database import users_db

def get_current_user(request: Request):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPUnauthorized(json_body={"error": "Missing or invalid token"})

    token = auth_header.split(" ")[1]
    try:
        payload = decode_token(token)
        username = payload.get("sub")
        if not username or username not in users_db:
            raise HTTPUnauthorized(json_body={"error": "Invalid user in token"})
        return users_db[username]
    except Exception:
        raise HTTPUnauthorized(json_body={"error": "Invalid or expired token"})
