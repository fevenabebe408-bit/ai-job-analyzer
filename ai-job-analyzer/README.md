# AI Job Analyzer (React + FastAPI + Firebase)

## Backend
```
cd backend
pip install -r requirements.txt
cp .env.example .env          # put serviceAccountKey.json in backend/ for Firebase
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
Without serviceAccountKey.json it runs with in-memory storage.

## Frontend
```
cd frontend
npm install
cp .env.example .env          # set VITE_API_URL (Codespaces: public forwarded URL of port 8000)
npm run dev
```
