from fastapi import FastAPI, Request, UploadFile, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from app.db import conn
from app.auth import hash_password, verify_password, create_token
from app.middleware import get_user
from app.vector_db import collection
from app.ai import ask_ai
from app.upload import save_file
from app.core.logger import logger

import uuid

app = FastAPI()

# ---------------- CORS ----------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- REQUEST MODELS ----------------
class AuthRequest(BaseModel):
    email: str
    password: str

class ChatRequest(BaseModel):
    prompt: str


# =========================================================
# 🔐 REGISTER
# =========================================================
@app.post("/register")
def register(body: AuthRequest):

    logger.info(f"REGISTER_ATTEMPT | email={body.email}")

    try:
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users (email, password) VALUES (%s, %s)",
            (body.email, hash_password(body.password))
        )

        conn.commit()

        logger.info(f"REGISTER_SUCCESS | email={body.email}")

        return {"msg": "registered"}

    except Exception as e:
        conn.rollback()
        logger.error(f"REGISTER_FAILED | email={body.email} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Registration failed")


# =========================================================
# 🔑 LOGIN
# =========================================================
@app.post("/login")
def login(body: AuthRequest):

    logger.info(f"LOGIN_ATTEMPT | email={body.email}")

    try:
        cur = conn.cursor()

        cur.execute(
            "SELECT id, password, role FROM users WHERE email=%s",
            (body.email,)
        )

        user = cur.fetchone()

        if not user:
            logger.warning(f"LOGIN_USER_NOT_FOUND | email={body.email}")
            raise HTTPException(status_code=404, detail="User not found")

        user_id, hashed, role = user

        if not verify_password(body.password, hashed):
            logger.warning(f"LOGIN_WRONG_PASSWORD | email={body.email}")
            raise HTTPException(status_code=401, detail="Invalid password")

        token = create_token(user_id, role)

        logger.info(f"LOGIN_SUCCESS | user_id={user_id} | role={role}")

        return {"token": token}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"LOGIN_ERROR | email={body.email} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Login failed")


# =========================================================
# 📁 FILE UPLOAD
# =========================================================
@app.post("/upload")
async def upload(request: Request, file: UploadFile):

    user = get_user(request)

    logger.info(f"UPLOAD_START | user_id={user['user_id']} | file={file.filename}")

    try:
        content = await file.read()
        save_file(file, content)

        text = content.decode("utf-8", errors="ignore")
        chunks = text.split("\n")

        for i, chunk in enumerate(chunks):
            if chunk.strip():
                collection.add(
                    documents=[chunk],
                    ids=[f"{file.filename}_{i}_{uuid.uuid4()}"],
                    metadatas=[{
                        "owner_id": user["user_id"],
                        "role": user["role"]
                    }]
                )

        cur = conn.cursor()
        cur.execute(
            "INSERT INTO files (filename, owner_id, role) VALUES (%s, %s, %s)",
            (file.filename, user["user_id"], user["role"])
        )
        conn.commit()

        logger.info(f"UPLOAD_SUCCESS | user_id={user['user_id']} | file={file.filename}")

        return {"msg": "uploaded"}

    except Exception as e:
        logger.error(f"UPLOAD_FAILED | user_id={user['user_id']} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Upload failed")


# =========================================================
# 💬 CHAT (RAG + AI)
# =========================================================
@app.post("/chat")
def chat(request: Request, body: ChatRequest):

    user = get_user(request)

    logger.info(f"CHAT_REQUEST | user_id={user['user_id']} | prompt={body.prompt[:50]}")

    try:
        # -------- VECTOR SEARCH --------
        results = collection.query(
            query_texts=[body.prompt],
            n_results=5
        )

        context = ""
        if results.get("documents"):
            context = " ".join(results["documents"][0])

        # -------- AI CALL --------
        answer = ask_ai(f"Context:\n{context}\n\nQuestion:\n{body.prompt}")

        # -------- SAVE CHAT --------
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO chats (user_id, message, response) VALUES (%s, %s, %s)",
            (user["user_id"], body.prompt, answer)
        )
        conn.commit()

        logger.info(f"CHAT_SUCCESS | user_id={user['user_id']}")

        return {"response": answer}

    except Exception as e:
        logger.error(f"CHAT_FAILED | user_id={user['user_id']} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Chat failed")
