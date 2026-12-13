"""Firestore wrapper. If no service account key is found, falls back to in-memory
storage so the app still runs while you set Firebase up."""
import os
import uuid
import time
from dotenv import load_dotenv

load_dotenv()

_db = None
_mem = {"cvs": {}, "jobs": {}}


def _init():
    global _db
    path = os.getenv("FIREBASE_KEY_PATH", "serviceAccountKey.json")
    if os.path.exists(path):
        import firebase_admin
        from firebase_admin import credentials, firestore
        if not firebase_admin._apps:
            firebase_admin.initialize_app(credentials.Certificate(path))
        _db = firestore.client()
        print("[firebase] connected to Firestore")
    else:
        print("[firebase] key not found -> using in-memory storage")


_init()


def using_firebase() -> bool:
    return _db is not None


def save_cv(data: dict) -> str:
    cv_id = uuid.uuid4().hex
    data = {**data, "created_at": time.time()}
    if _db:
        _db.collection("cvs").document(cv_id).set(data)
    else:
        _mem["cvs"][cv_id] = data
    return cv_id


def get_cv(cv_id: str):
    if _db:
        doc = _db.collection("cvs").document(cv_id).get()
        return doc.to_dict() if doc.exists else None
    return _mem["cvs"].get(cv_id)


def list_jobs() -> list:
    if _db:
        return [{**d.to_dict(), "id": d.id} for d in _db.collection("jobs").stream()]
    return list(_mem["jobs"].values())


def seed_jobs(jobs: list):
    for j in jobs:
        job_id = uuid.uuid4().hex[:10]
        j = {**j, "id": job_id}
        if _db:
            _db.collection("jobs").document(job_id).set(j)
        else:
            _mem["jobs"][job_id] = j


def save_recommendations(cv_id: str, recs: list):
    if _db:
        _db.collection("recommendations").document(cv_id).set({"items": recs, "created_at": time.time()})
