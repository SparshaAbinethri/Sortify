"""Email Agent API
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from graph.workflow import process_email
from tools.mock_apis import read_emails, get_all_tickets

app = FastAPI(
    title="Email Agent API",
    description="AI-powered email triage and routing agent",
    version="1.0.0",
)


class EmailInput(BaseModel):
    id: str
    from_email: str
    subject: str
    body: str


@app.get("/")
def root():
    return {"status": "running", "agent": "Email Triage Agent v1.0"}


@app.post("/process-email")
def process_single_email(email_input: EmailInput):
    email = {
        "id": email_input.id,
        "from": email_input.from_email,
        "subject": email_input.subject,
        "body": email_input.body,
        "read": False,
    }

    try:
        result = process_email(email)
        return {
            "success": True,
            "email_id": email_input.id,
            "category": result["classification"].get("category"),
            "priority": result["classification"].get("priority"),
            "assigned_team": result["classification"].get("assigned_team"),
            "ticket_id": result.get("ticket", {}).get("ticket_id"),
            "action_taken": result.get("action_taken"),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/process-inbox")
def process_inbox(limit: int = 5):
    emails = read_emails(limit=limit)

    if not emails:
        return {"message": "No unread emails", "processed": 0}

    results = []
    for email in emails:
        try:
            result = process_email(email)
            results.append({
                "email_id": email["id"],
                "subject": email["subject"],
                "category": result["classification"].get("category"),
                "action": result.get("action_taken"),
            })
        except Exception as e:
            results.append({"email_id": email["id"], "error": str(e)})

    return {"processed": len(results), "results": results}


@app.get("/tickets")
def get_tickets():
    tickets = get_all_tickets()
    return {"total": len(tickets), "tickets": tickets}


# Run: uvicorn api.main:app --reload
