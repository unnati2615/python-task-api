# auth.py
from sanic.response import json
from functools import wraps
from utils import decode_token
from database import users_db

def protected(f):
    @wraps(f)
    async def decorated(request, *args, **kwargs):
        auth = request.headers.get("Authorization", None)
        if not auth or not auth.startswith("Bearer "):
            return json({"error": "Token missing"}, status=401)
        try:
            token = auth.split(" ")[1]
            payload = decode_token(token)
            username = payload.get("sub")
            if not username or username not in users_db:
                raise Exception()
            request.ctx.user = users_db[username]
        except:
            return json({"error": "Invalid or expired token"}, status=401)
        return await f(request, *args, **kwargs)
    return decorated
