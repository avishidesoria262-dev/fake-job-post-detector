from contextlib import contextmanager
from pathlib import Path
import logging
import re
import sqlite3

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator


# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Load model
MODEL_PATH = BASE_DIR / "fake_job_post_detector_model.pkl"
model = joblib.load(MODEL_PATH)

# User database
DB_PATH = BASE_DIR / "users.db"
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@contextmanager
def _get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with _get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                age INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


init_db()

app = FastAPI(
    title="Fake Job Post Detector",
    description="API for detecting potentially fraudulent job postings.",
    version="1.1.0"
)

# Enable CORS for local testing and frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


class JobInput(BaseModel):
    title: str = Field(..., min_length=1, max_length=300)
    company_profile: str = Field(default="", max_length=15000)
    description: str = Field(default="", max_length=30000)
    requirements: str = Field(default="", max_length=15000)

    employment_type: str = Field(default="Unknown", max_length=100)
    required_experience: str = Field(default="Unknown", max_length=100)
    required_education: str = Field(default="Unknown", max_length=100)

    telecommuting: int = Field(default=0, ge=0, le=1)
    has_company_logo: int = Field(default=1, ge=0, le=1)
    has_questions: int = Field(default=0, ge=0, le=1)

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Job title must not be empty.")
        return stripped


class UserRegister(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    phone: str = Field(..., min_length=5, max_length=25)
    email: str = Field(..., min_length=5, max_length=120)
    age: int = Field(..., ge=13, le=120)

    @field_validator("name", "phone")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Field must not be empty.")
        return stripped

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not _EMAIL_RE.match(cleaned):
            raise ValueError("Enter a valid email address.")
        return cleaned


class UserLogin(BaseModel):
    email: str = Field(..., min_length=5, max_length=120)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not _EMAIL_RE.match(cleaned):
            raise ValueError("Enter a valid email address.")
        return cleaned


_FEATURE_LABELS = {
    "cat__employment_type_": "Employment: ",
    "cat__required_experience_": "Experience: ",
    "cat__required_education_": "Education: ",
    "num__telecommuting": "Remote work",
    "num__has_company_logo": "Has company logo",
    "num__has_questions": "Has screening questions",
}


def _format_feature_name(raw_name: str) -> str:
    """Convert a ColumnTransformer feature name into a user-friendly label."""
    if raw_name in _FEATURE_LABELS:
        return _FEATURE_LABELS[raw_name]
    if raw_name.startswith("text__"):
        return f'Keyword: "{raw_name[len("text__"):]}"'
    for prefix, label in _FEATURE_LABELS.items():
        if raw_name.startswith(prefix):
            return f"{label}{raw_name[len(prefix):]}"
    return raw_name


def _extract_signals(input_data: pd.DataFrame, top_k: int = 5) -> dict:
    """Return top positive (fraud-risk) and negative (genuine) feature contributions."""
    preprocessor = model.named_steps.get("preprocessor")
    classifier = model.named_steps.get("classifier")
    if preprocessor is None or classifier is None or not hasattr(classifier, "coef_"):
        return {"risk": [], "genuine": []}

    transformed = preprocessor.transform(input_data)
    row = transformed[0]
    if hasattr(row, "tocoo"):
        coo = row.tocoo()
        indices = coo.col
        values = coo.data
    else:
        arr = np.asarray(row).ravel()
        indices = np.flatnonzero(arr)
        values = arr[indices]

    if len(indices) == 0:
        return {"risk": [], "genuine": []}

    # coef_[0] aligns with classes_[1]; flip sign if class 1 is at index 0.
    fraud_index = list(classifier.classes_).index(1)
    sign = 1.0 if fraud_index == 1 else -1.0
    coefs = classifier.coef_[0][indices] * sign
    contributions = values * coefs

    feature_names = preprocessor.get_feature_names_out()
    pairs = [
        (_format_feature_name(feature_names[idx]), float(contrib))
        for idx, contrib in zip(indices, contributions)
    ]

    risk = [
        {"feature": name, "impact": round(val, 3)}
        for name, val in sorted(pairs, key=lambda x: x[1], reverse=True)
        if val > 0
    ][:top_k]
    genuine = [
        {"feature": name, "impact": round(abs(val), 3)}
        for name, val in sorted(pairs, key=lambda x: x[1])
        if val < 0
    ][:top_k]

    return {"risk": risk, "genuine": genuine}


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/logo.svg")
@app.get("/favicon.ico")
def logo():
    return FileResponse(BASE_DIR / "logo.svg", media_type="image/svg+xml")


@app.get("/health")
def health():
    return {"status": "healthy", "model_loaded": model is not None}


@app.post("/auth/register")
def register_user(user: UserRegister):
    init_db()
    try:
        with _get_db() as conn:
            cursor = conn.execute(
                "INSERT INTO users (name, phone, email, age) VALUES (?, ?, ?, ?)",
                (user.name, user.phone, user.email, user.age),
            )
            row = conn.execute(
                "SELECT id, name, phone, email, age, created_at FROM users WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()
        return {"user": dict(row)}
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists. Please sign in.",
        )


@app.post("/auth/login")
def login_user(payload: UserLogin):
    init_db()
    with _get_db() as conn:
        row = conn.execute(
            "SELECT id, name, phone, email, age, created_at FROM users WHERE email = ?",
            (payload.email,),
        ).fetchone()
    if row is None:
        raise HTTPException(
            status_code=404,
            detail="No account found with this email. Please create an account.",
        )
    return {"user": dict(row)}


@app.post("/auth/logout")
def logout_user():
    return {"status": "logged_out"}


@app.post("/predict")
def predict(job: JobInput):
    try:
        # Combine text features exactly as during training
        text = " ".join([
            job.title.strip(),
            job.company_profile.strip(),
            job.description.strip(),
            job.requirements.strip(),
        ]).strip()

        input_data = pd.DataFrame([{
            "text": text,
            "employment_type": job.employment_type,
            "required_experience": job.required_experience,
            "required_education": job.required_education,
            "telecommuting": job.telecommuting,
            "has_company_logo": job.has_company_logo,
            "has_questions": job.has_questions
        }])

        prediction = int(model.predict(input_data)[0])
        probabilities = model.predict_proba(input_data)[0]

        fraud_index = list(model.classes_).index(1)
        fraud_probability = float(probabilities[fraud_index])
        signals = _extract_signals(input_data)

        return {
            "fraudulent": prediction,
            "probability": fraud_probability,
            "signals": signals,
        }

    except Exception:
        logger.exception("Prediction failed")
        raise HTTPException(
            status_code=500,
            detail="Prediction could not be completed."
        )