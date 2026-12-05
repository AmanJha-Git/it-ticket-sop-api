import json
import os
import sqlite3
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from google import genai
from pydantic import BaseModel, Field

from sops_data import SAMPLE_SOPS

# ---------------------------------------------------------
# 1. Initialize FastAPI App, Gemini Client & SQLite DB
# ---------------------------------------------------------
app = FastAPI(
    title="IT Ticket & SOP Resolution REST API",
    description="REST API that matches IT tickets with sample SOPs, generates fix steps via Gemini, and stores history in SQLite.",
    version="1.0.0"
)

DB_PATH = "tickets_history.db"


def get_gemini_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY environment variable is not set."
        )
    return genai.Client(api_key=api_key)


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ticket_resolutions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            matched_sop_id TEXT,
            resolution_steps TEXT NOT NULL,
            checklist TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


init_db()


# ---------------------------------------------------------
# 2. Request & Response Models (Pydantic / OOP)
# ---------------------------------------------------------
class TicketRequest(BaseModel):
    title: str = Field(..., min_length=3, example="Workstation failing policy sync")
    description: str = Field(..., min_length=5, example="Device shows sync failed and not compliant after restart.")


class TicketResolutionResponse(BaseModel):
    ticket_id: int
    title: str
    matched_sop_id: Optional[str]
    resolution_steps: List[str]
    checklist: List[str]
    created_at: str


# ---------------------------------------------------------
# 3. Helper Function: Simple Keyword SOP Matcher
# ---------------------------------------------------------
def find_matching_sop(text: str) -> Optional[dict]:
    text_lower = text.lower()
    best_sop = None
    best_score = 0

    for sop in SAMPLE_SOPS:
        keywords = [kw.strip().lower() for kw in sop["symptoms"].split(",")]
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > best_score:
            best_score = score
            best_sop = sop

    return best_sop if best_score > 0 else SAMPLE_SOPS[0]


# ---------------------------------------------------------
# 4. REST API Endpoints
# ---------------------------------------------------------
@app.get("/health")
def health_check():
    return {"status": "ok", "service": "IT Ticket & SOP Resolution REST API"}


@app.post("/resolve-ticket", response_model=TicketResolutionResponse)
def resolve_ticket(payload: TicketRequest):
    combined_text = f"{payload.title}. {payload.description}"
    matched_sop = find_matching_sop(combined_text)

    sop_context = (
        f"Matched SOP ID: {matched_sop['id']} ({matched_sop['topic']})\n"
        f"Reference Steps: {matched_sop['steps']}\n"
        f"Reference Checklist: {matched_sop['checklist']}"
        if matched_sop
        else "No specific SOP matched."
    )

    prompt = f"""
You are an IT support assistant. Based on the ticket and reference SOP below, return ONLY valid JSON
with two keys:
- "resolution_steps": a list of clear, concise troubleshooting steps (strings)
- "checklist": a list of verification/closure checklist items (strings)

Ticket Title: {payload.title}
Ticket Description: {payload.description}
{sop_context}
"""

    client = get_gemini_client()

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        ai_data = json.loads(response.text)
        steps = ai_data.get("resolution_steps") or matched_sop["steps"]
        checklist = ai_data.get("checklist") or matched_sop["checklist"]
    except Exception as exc:
        # Fallback to SOP steps if AI call or JSON parsing fails
        steps = matched_sop["steps"] if matched_sop else ["Investigate logs and reproduce issue."]
        checklist = matched_sop["checklist"] if matched_sop else ["Verify fix and close ticket."]
        # Log error in console for debugging
        print(f"Gemini fallback triggered due to: {exc}")

    created_at = datetime.utcnow().isoformat()
    matched_sop_id = matched_sop["id"] if matched_sop else None

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO ticket_resolutions
        (title, description, matched_sop_id, resolution_steps, checklist, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        payload.title,
        payload.description,
        matched_sop_id,
        json.dumps(steps),
        json.dumps(checklist),
        created_at,
    ))
    ticket_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return TicketResolutionResponse(
        ticket_id=ticket_id,
        title=payload.title,
        matched_sop_id=matched_sop_id,
        resolution_steps=steps,
        checklist=checklist,
        created_at=created_at,
    )


@app.get("/tickets")
def list_tickets():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, title, description, matched_sop_id, resolution_steps, checklist, created_at
        FROM ticket_resolutions
        ORDER BY id DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    results = []
    for row in rows:
        results.append({
            "ticket_id": row[0],
            "title": row[1],
            "description": row[2],
            "matched_sop_id": row[3],
            "resolution_steps": json.loads(row[4]),
            "checklist": json.loads(row[5]),
            "created_at": row[6],
        })
    return {"total": len(results), "tickets": results}