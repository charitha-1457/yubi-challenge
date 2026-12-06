
import json
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from src.ingestion import validate_call, load_calls
from src.policy_engine import audit_calls
from src.database.db import (
    initialize_db,
    save_audit,
    get_audit_history,
    get_audit_by_id,get_dashboard_metrics
)


# Initialize application
app = FastAPI(
    title="AI Voice Agent Safety Monitoring API",
    description="API for validating and auditing AI voice agent calls.",
    version="1.0.0"
)

# Initialize SQLite database
initialize_db()

BASE_DIR = Path(__file__).resolve().parents[2]

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)


# Health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "AI Voice Agent Safety Monitoring API is running."
    }


# Audit JSON data through API
@app.post("/audit")
def audit_json_calls(calls: list):

    validation_errors = []

    for index, call in enumerate(calls):
        errors = validate_call(call)

        if errors:
            validation_errors.append({
                "call_index": index,
                "errors": errors
            })

    if validation_errors:
        raise HTTPException(
            status_code=422,
            detail=validation_errors
        )

    results = audit_calls(calls)

    # Store results in SQLite
    audit_id = save_audit(
        "direct_api_audit.json",
        results
    )

    return {
        "audit_id": audit_id,
        "total_calls": len(calls),
        "results": results,
        "message": "Audit completed and saved successfully."
    }


# Upload and audit JSON file
@app.post("/audit/upload")
async def audit_uploaded_file(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".json"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a JSON file."
        )

    try:
        contents = await file.read()
        calls = json.loads(contents)

    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON file."
        )

    finally:
        await file.close()

    if not isinstance(calls, list):
        raise HTTPException(
            status_code=422,
            detail="The JSON file must contain a list of calls."
        )

    validation_errors = []

    for index, call in enumerate(calls):
        errors = validate_call(call)

        if errors:
            validation_errors.append({
                "call_index": index,
                "errors": errors
            })

    if validation_errors:
        raise HTTPException(
            status_code=422,
            detail=validation_errors
        )

    results = audit_calls(calls)

    # Store uploaded file results in SQLite
    audit_id = save_audit(
        file.filename,
        results
    )

    return {
        "audit_id": audit_id,
        "filename": file.filename,
        "total_calls": len(calls),
        "results": results,
        "message": "Audit completed and saved successfully."
    }


# Dashboard
@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    metrics = get_dashboard_metrics()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context=metrics
    )


# Upload page
@app.get("/upload", response_class=HTMLResponse)
def upload_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="upload.html",
        context={}
    )

# Get all saved audit history
@app.get("/audit/history")
def audit_history_api():

    history = get_audit_history()

    return {
        "total_audits": len(history),
        "audits": history
    }

# Get complete report for a particular audit
@app.get("/audit/history/{audit_id}")
def audit_detail_api(audit_id: int):

    audit = get_audit_by_id(audit_id)

    if audit is None:
        raise HTTPException(
            status_code=404,
            detail="Audit record not found."
        )

    return audit
@app.get("/history", response_class=HTMLResponse)
def history_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="history.html",
        context={}
    )
@app.get("/policies", response_class=HTMLResponse)
def policies_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="policies.html",
        context={}
    )
