from fastapi import Request, HTTPException
from app.auth import decode_token

def get_user(request: Request):

    auth = request.headers.get("Authorization")

    if not auth:
        raise HTTPException(401, "No token")

    try:
        token = auth.replace("Bearer ", "")
        return decode_token(token)

    except Exception:
        raise HTTPException(401, "Invalid token")
