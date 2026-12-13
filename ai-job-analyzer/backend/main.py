from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import firebase_db as db
from jobs_seed import JOBS
from ml_engine import extract_text, is_cv, extract_skills, recommend, chat_reply

app = FastAPI(title="AI Job Analyzer")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.on_event("startup")
def startup():
    if not db.list_jobs():
        db.seed_jobs(JOBS)


@app.get("/health")
def health():
    return {"ok": True, "firebase": db.using_firebase()}


@app.get("/jobs")
def jobs():
    return db.list_jobs()


@app.post("/upload-cv")
async def upload_cv(file: UploadFile = File(...)):
    data = await file.read()
    try:
        text = extract_text(file.filename or "", data)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception:
        raise HTTPException(400, "Could not read the file.")

    if not is_cv(text):
        return {"is_cv": False, "message": "This file does not look like a CV. Please upload your CV again."}

    skills = extract_skills(text)
    cv_id = db.save_cv({"filename": file.filename, "text": text[:20000], "skills": skills})
    recs = recommend(text, skills, db.list_jobs())
    db.save_recommendations(cv_id, recs)
    return {"is_cv": True, "cv_id": cv_id, "skills": skills, "recommendations": recs}


@app.get("/recommend/{cv_id}")
def get_recommendations(cv_id: str):
    cv = db.get_cv(cv_id)
    if not cv:
        raise HTTPException(404, "CV not found")
    return recommend(cv["text"], cv["skills"], db.list_jobs())


class ChatIn(BaseModel):
    message: str
    cv_id: str | None = None


@app.post("/chat")
def chat(body: ChatIn):
    cv = db.get_cv(body.cv_id) if body.cv_id else None
    recs = recommend(cv["text"], cv["skills"], db.list_jobs()) if cv else None
    return {"reply": chat_reply(body.message, cv, recs)}
