from bottle import request, HTTPResponse
from utils import decode_token
from database import users_db

def get_current_user():
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPResponse(status=401, body={"error": "Missing or invalid token"})
    token = auth_header.split(" ")[1]
    try:
        payload = decode_token(token)
        username = payload.get("sub")
        if username is None or username not in users_db:
            raise HTTPResponse(status=401, body={"error": "Invalid token or user"})
        return users_db[username]
    except Exception as e:
        raise HTTPResponse(status=401, body={"error": "Token error"})
