import jwt
import datetime
import bcrypt
from app.config import JWT_SECRET

# ---------------- PASSWORD ----------------
def hash_password(password: str):
    password = password.encode("utf-8")[:72]  # bcrypt limit fix
    return bcrypt.hashpw(password, bcrypt.gensalt()).decode()

def verify_password(password: str, hashed: str):
    password = password.encode("utf-8")[:72]
    return bcrypt.checkpw(password, hashed.encode())

# ---------------- JWT ----------------
def create_token(user_id, role):
    payload = {
        "user_id": user_id,
        "role": role,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(days=7)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

def decode_token(token):
    return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
