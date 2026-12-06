"""VoiceGuard AI REST API."""
from datetime import datetime, timezone
from typing import List, Optional
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.database.db import init_db, save_call, get_metrics, recent_calls
from src.detection.safety_detector import analyze_transcript
from src.processing.batch import analyze_batch

app = FastAPI(
    title="VoiceGuard AI",
    description="Auditable safety monitoring for autonomous voice-agent conversations.",
    version="1.0.0",
)


@app.on_event("startup")
def startup():
    init_db()


class AnalyzeRequest(BaseModel):
    transcript: str = Field(..., min_length=1, max_length=20000)


class CallRequest(BaseModel):
    call_id: Optional[str] = None
    agent_id: str = Field(default="demo-agent", min_length=1, max_length=100)
    transcript: str = Field(..., min_length=1, max_length=20000)


class BatchRequest(BaseModel):
    calls: List[CallRequest] = Field(..., min_length=1, max_length=5000)


@app.get("/")
def home():
    return {"message": "Welcome to VoiceGuard AI", "status": "Running", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/v1/analyze")
def analyze(request: AnalyzeRequest):
    return analyze_transcript(request.transcript)


@app.post("/api/v1/calls")
def ingest_call(request: CallRequest):
    result = analyze_transcript(request.transcript)
    record = {
        "call_id": request.call_id or str(uuid4()),
        "agent_id": request.agent_id,
        "transcript": request.transcript,
        **result,
    }
    save_call(record)
    return record


@app.post("/api/v1/batch")
def ingest_batch(request: BatchRequest):
    records = []
    for call in request.calls:
        result = analyze_transcript(call.transcript)
        record = {
            "call_id": call.call_id or str(uuid4()),
            "agent_id": call.agent_id,
            "transcript": call.transcript,
            **result,
        }
        records.append(record)
    # Persist after analysis; IDs are unique per request unless caller intentionally reuses one.
    for record in records:
        save_call(record)
    return {"processed": len(records), "flagged": sum(r["violation_detected"] for r in records),
            "results": records}


@app.get("/api/v1/metrics")
def metrics():
    return get_metrics()


@app.get("/api/v1/calls")
def calls(limit: int = 100):
    if limit < 1 or limit > 1000:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 1000")
    return {"calls": recent_calls(limit)}
