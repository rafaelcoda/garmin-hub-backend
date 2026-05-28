"""
Garmin Hub — Backend FastAPI + garth
Autentica no Garmin Connect com email/senha e serve dados via REST.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import garth
import os
import json
from datetime import date, timedelta
from typing import Optional

# ─── Config ───────────────────────────────────────────────────────────────────

GARMIN_EMAIL    = os.environ["GARMIN_EMAIL"]
GARMIN_PASSWORD = os.environ["GARMIN_PASSWORD"]
FRONTEND_URL    = os.environ.get("FRONTEND_URL", "*")
TOKENS_FILE     = "/tmp/garth_tokens"

# ─── Startup: autenticar e cachear tokens ─────────────────────────────────────

def get_client() -> garth.Client:
    client = garth.Client()
    try:
        client.load(TOKENS_FILE)
        # testa se o token ainda é válido
        client.connectapi("/userprofile-service/userprofile")
    except Exception:
        client.login(GARMIN_EMAIL, GARMIN_PASSWORD)
        client.dump(TOKENS_FILE)
    return client

@asynccontextmanager
async def lifespan(app: FastAPI):
    # pré-autentica no startup
    try:
        get_client()
        print("✓ Garmin autenticado com sucesso")
    except Exception as e:
        print(f"⚠ Falha na autenticação Garmin: {e}")
    yield

# ─── App ──────────────────────────────────────────────────────────────────────

app = FastAPI(title="Garmin Hub API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Helper ───────────────────────────────────────────────────────────────────

def garmin_get(path: str, params: dict = {}) -> dict:
    client = get_client()
    try:
        return client.connectapi(path, params=params)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

def date_range(days: int = 7):
    end   = date.today()
    start = end - timedelta(days=days)
    return str(start), str(end)

# ─── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/profile")
def profile():
    return garmin_get("/userprofile-service/userprofile")

@app.get("/api/dailies")
def dailies(start: Optional[str] = None, end: Optional[str] = None, days: int = 7):
    s, e = (start, end) if start and end else date_range(days)
    data = garmin_get("/wellness-service/wellness/dailySummaryChart", {
        "start": s, "end": e
    })
    return {"dailies": data, "start": s, "end": e}

@app.get("/api/activities")
def activities(start: Optional[str] = None, end: Optional[str] = None, days: int = 30, limit: int = 20):
    s, e = (start, end) if start and end else date_range(days)
    data = garmin_get("/activitylist-service/activities/search/activities", {
        "startDate": s, "endDate": e, "limit": limit, "start": 0
    })
    return {"activities": data}

@app.get("/api/activities/{activity_id}")
def activity_detail(activity_id: str):
    return garmin_get(f"/activity-service/activity/{activity_id}")

@app.get("/api/sleep")
def sleep(start: Optional[str] = None, end: Optional[str] = None, days: int = 14):
    s, e = (start, end) if start and end else date_range(days)
    data = garmin_get("/wellness-service/wellness/dailySleepData", {
        "startDate": s, "endDate": e
    })
    return {"sleeps": data, "start": s, "end": e}

@app.get("/api/hrv")
def hrv(start: Optional[str] = None, end: Optional[str] = None, days: int = 14):
    s, e = (start, end) if start and end else date_range(days)
    data = garmin_get("/hrv-service/hrv/startdate/{}/enddate/{}".format(s, e))
    return {"hrv": data}

@app.get("/api/heart-rate")
def heart_rate(date_str: Optional[str] = None):
    d = date_str or str(date.today())
    data = garmin_get(f"/wellness-service/wellness/dailyHeartRate/{d}")
    return {"heartRate": data, "date": d}

@app.get("/api/steps")
def steps(start: Optional[str] = None, end: Optional[str] = None, days: int = 7):
    s, e = (start, end) if start and end else date_range(days)
    data = garmin_get("/wellness-service/wellness/dailySummaryChart", {
        "start": s, "end": e
    })
    return {"steps": data}

@app.get("/api/body-battery")
def body_battery(start: Optional[str] = None, end: Optional[str] = None, days: int = 7):
    s, e = (start, end) if start and end else date_range(days)
    data = garmin_get("/wellness-service/wellness/bodyBattery/reports/daily", {
        "startDate": s, "endDate": e
    })
    return {"bodyBattery": data}

@app.get("/api/stress")
def stress(start: Optional[str] = None, end: Optional[str] = None, days: int = 7):
    s, e = (start, end) if start and end else date_range(days)
    data = garmin_get("/wellness-service/wellness/dailyStress", {
        "startDate": s, "endDate": e
    })
    return {"stress": data}

@app.get("/api/body-composition")
def body_composition(start: Optional[str] = None, end: Optional[str] = None, days: int = 30):
    s, e = (start, end) if start and end else date_range(days)
    data = garmin_get("/weight-service/weight/dateRange", {
        "startDate": s, "endDate": e
    })
    return {"bodyComposition": data}

@app.get("/api/summary")
def summary():
    """Retorna todas as métricas do dia atual de uma vez."""
    today = str(date.today())
    yesterday = str(date.today() - timedelta(days=1))

    results = {}

    try:
        results["dailies"] = garmin_get(
            "/wellness-service/wellness/dailySummaryChart",
            {"start": yesterday, "end": today}
        )
    except:
        results["dailies"] = []

    try:
        results["heartRate"] = garmin_get(
            f"/wellness-service/wellness/dailyHeartRate/{today}"
        )
    except:
        results["heartRate"] = {}

    try:
        results["bodyBattery"] = garmin_get(
            "/wellness-service/wellness/bodyBattery/reports/daily",
            {"startDate": yesterday, "endDate": today}
        )
    except:
        results["bodyBattery"] = []

    try:
        results["stress"] = garmin_get(
            "/wellness-service/wellness/dailyStress",
            {"startDate": yesterday, "endDate": today}
        )
    except:
        results["stress"] = []

    return results
