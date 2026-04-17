🧱 STEP 1 — CREATE USERS TABLE
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email TEXT UNIQUE,
    password TEXT,
    role TEXT DEFAULT 'user'
);
🧱 STEP 2 — CREATE FILES TABLE
CREATE TABLE files (
    id SERIAL PRIMARY KEY,
    filename TEXT,
    owner_id INT,
    role TEXT
);
🧱 STEP 3 — CREATE CHATS TABLE
CREATE TABLE chats (
    id SERIAL PRIMARY KEY,
    user_id INT,
    message TEXT,
    response TEXT
);




🧱 STEP 1 — CHECK DATABASE
Enter Postgres container:
docker exec -it ai_postgres psql -U ai_user -d ai_db
Check tables:
\dt

You MUST see:

users
chats
files
If NOT → please create table by the above command

🧪 STEP 2 — TEST REGISTER
curl -X POST http://localhost:8000/register \
-H "Content-Type: application/json" \
-d '{"email":"test@test.com","password":"123456"}'
✅ Expected:
{"msg":"User registered"}
❌ If error:

Run logs:

docker logs ai_backend
🧪 STEP 3 — CHECK USER IN DB

Inside Postgres:

SELECT * FROM users;
✅ You should see:
id | email           | password (hashed) | role
1  | test@test.com   | $2b$...           | user
🧪 STEP 4 — TEST LOGIN
curl -X POST http://localhost:8000/login \
-H "Content-Type: application/json" \
-d '{"email":"test@test.com","password":"123456"}'
✅ Expected:
{
  "token": "eyJhbGciOiJIUzI1NiIs..."
}
🔐 STEP 5 — TEST PROTECTED ROUTE (/chat)

❗ Without token (should fail):

curl -X POST http://localhost:8000/chat \
-H "Content-Type: application/json" \
-d '{"prompt":"hello"}'
✅ Expected:
{"detail":"No token"}
✅ WITH TOKEN

Replace YOUR_TOKEN

curl -X POST http://localhost:8000/chat \
-H "Content-Type: application/json" \
-H "Authorization: Bearer YOUR_TOKEN" \
-d '{"prompt":"hello"}'
✅ Expected:
{
  "response": "AI response..."
}
🧪 STEP 6 — TEST FILE UPLOAD

Create file:

echo "This is company policy document" > test.txt

Upload:

curl -X POST http://localhost:8000/upload \
-H "Authorization: Bearer YOUR_TOKEN" \
-F "file=@test.txt"
✅ Expected:
{"msg":"File uploaded"}
🧪 STEP 7 — TEST RAG (IMPORTANT)

Now ask:

curl -X POST http://localhost:8000/chat \
-H "Authorization: Bearer YOUR_TOKEN" \
-H "Content-Type: application/json" \
-d '{"prompt":"What is company policy?"}'
✅ Expected:

👉 AI uses uploaded file context

🧪 STEP 8 — CHECK CHAT HISTORY
SELECT * FROM chats;




🚀 1. DOWNLOAD OLLAMA MODEL

Run this:

docker exec -it ai_ollama ollama pull llama3
⏳ What happens
It will start downloading (~4–5 GB)
Takes time depending on your internet
You’ll see progress in terminal
✅ 2. VERIFY MODEL INSTALLED
docker exec -it ai_ollama ollama list
✔ Expected output:
NAME      SIZE
llama3    4.x GB
🧪 3. TEST OLLAMA DIRECTLY

Run:

curl http://localhost:11434/api/generate \
-d '{"model":"llama3","prompt":"hello","stream":false}'
✔ Expected:
{
  "response": "Hello! How can I help you?"
}
🔥 4. TEST YOUR BACKEND
curl -X POST http://localhost:8000/chat \
-H "Content-Type: application/json" \
-H "Authorization: Bearer YOUR_TOKEN" \
-d '{"prompt":"hello"}'
✔ Expected:
{
  "response": "AI response..."
}
