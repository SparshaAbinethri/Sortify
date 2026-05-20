"""
Mock APIs — Real world లో ఇవి actual email/CRM/ticket services అవుతాయి
(Gmail API, Salesforce, Jira etc.)
ఇప్పుడు fake data తో simulate చేస్తున్నాం
"""

import random
from datetime import datetime
from typing import Optional

# ─────────────────────────────────────────
# FAKE EMAIL INBOX
# ─────────────────────────────────────────

FAKE_EMAILS = [
    {
        "id": "email_001",
        "from": "john.doe@gmail.com",
        "subject": "Can't login to my account",
        "body": "Hi, I've been trying to login for 2 days now. It keeps saying 'invalid credentials' but I haven't changed my password. Please help ASAP.",
        "timestamp": "2024-01-15T09:23:00Z",
        "read": False,
    },
    {
        "id": "email_002",
        "from": "sarah.k@yahoo.com",
        "subject": "Wrong charge on my bill",
        "body": "Hello, I was charged $99 but my plan is supposed to be $49/month. I need this refunded immediately. This is unacceptable.",
        "timestamp": "2024-01-15T10:05:00Z",
        "read": False,
    },
    {
        "id": "email_003",
        "from": "mike.t@company.com",
        "subject": "How do I export my data?",
        "body": "Hey team, quick question — where can I find the data export option? I looked in settings but couldn't find it. Thanks!",
        "timestamp": "2024-01-15T10:45:00Z",
        "read": False,
    },
    {
        "id": "email_004",
        "from": "angry.customer@gmail.com",
        "subject": "WORST SERVICE EVER",
        "body": "I have been a customer for 3 years and this is how you treat me?? My account got suspended WITHOUT WARNING. I am posting about this on every review site. Fix this NOW.",
        "timestamp": "2024-01-15T11:00:00Z",
        "read": False,
    },
    {
        "id": "email_005",
        "from": "promo@spamsite.com",
        "subject": "You won $1,000,000!!!",
        "body": "Congratulations! Click here to claim your prize. Limited time offer!!!",
        "timestamp": "2024-01-15T11:30:00Z",
        "read": False,
    },
    {
        "id": "email_006",
        "from": "dev.user@startup.io",
        "subject": "API returning 500 errors",
        "body": "Hi, since yesterday our integration is getting 500 errors on POST /api/v2/orders. This is blocking our production deployment. Error: Internal Server Error. Trace ID: abc-123.",
        "timestamp": "2024-01-15T12:00:00Z",
        "read": False,
    },
]


def read_emails(limit: int = 5) -> list[dict]:
    """Inbox నుండి unread emails తీసుకో"""
    unread = [e for e in FAKE_EMAILS if not e["read"]]
    return unread[:limit]


def get_email_by_id(email_id: str) -> Optional[dict]:
    """Specific email తీసుకో"""
    for email in FAKE_EMAILS:
        if email["id"] == email_id:
            return email
    return None


def mark_email_read(email_id: str) -> bool:
    """Email read గా mark చేయి"""
    for email in FAKE_EMAILS:
        if email["id"] == email_id:
            email["read"] = True
            return True
    return False


def send_reply(email_id: str, reply_body: str) -> dict:
    """Email reply పంపు"""
    email = get_email_by_id(email_id)
    if not email:
        return {"success": False, "error": "Email not found"}

    print(f"\n📧 REPLY SENT to {email['from']}")
    print(f"Subject: Re: {email['subject']}")
    print(f"Body:\n{reply_body}\n")

    return {
        "success": True,
        "reply_id": f"reply_{random.randint(1000,9999)}",
        "sent_at": datetime.now().isoformat(),
        "to": email["from"],
    }


# ─────────────────────────────────────────
# FAKE CRM (Customer Database)
# ─────────────────────────────────────────

FAKE_CUSTOMERS = {
    "john.doe@gmail.com": {
        "id": "cust_001",
        "name": "John Doe",
        "plan": "Pro ($49/month)",
        "since": "2022-03-15",
        "tickets_open": 0,
        "tickets_total": 3,
        "status": "active",
        "notes": "Long-term customer, usually satisfied",
    },
    "sarah.k@yahoo.com": {
        "id": "cust_002",
        "name": "Sarah K",
        "plan": "Basic ($49/month)",
        "since": "2023-11-01",
        "tickets_open": 1,
        "tickets_total": 5,
        "status": "active",
        "notes": "Had billing issue last month too",
    },
    "mike.t@company.com": {
        "id": "cust_003",
        "name": "Mike Thompson",
        "plan": "Enterprise ($299/month)",
        "since": "2021-06-20",
        "tickets_open": 0,
        "tickets_total": 1,
        "status": "active",
        "notes": "Enterprise client — priority support",
    },
    "angry.customer@gmail.com": {
        "id": "cust_004",
        "name": "Robert Angry",
        "plan": "Pro ($49/month)",
        "since": "2021-01-10",
        "tickets_open": 2,
        "tickets_total": 12,
        "status": "suspended",
        "notes": "Account suspended due to payment failure",
    },
    "dev.user@startup.io": {
        "id": "cust_005",
        "name": "Dev User",
        "plan": "Developer ($99/month)",
        "since": "2023-08-01",
        "tickets_open": 0,
        "tickets_total": 2,
        "status": "active",
        "notes": "API-heavy user",
    },
}


def get_customer_info(email: str) -> dict:
    """Customer details CRM నుండి తీసుకో"""
    customer = FAKE_CUSTOMERS.get(email)
    if customer:
        return {"found": True, **customer}
    return {"found": False, "email": email, "status": "unknown"}


# ─────────────────────────────────────────
# FAKE TICKET SYSTEM (Jira-like)
# ─────────────────────────────────────────

TICKET_STORE = []


def create_ticket(
    email_id: str,
    customer_email: str,
    category: str,
    priority: str,
    summary: str,
    assigned_team: str,
) -> dict:
    """Support ticket create చేయి"""
    ticket_id = f"TICKET-{random.randint(1000, 9999)}"
    ticket = {
        "ticket_id": ticket_id,
        "email_id": email_id,
        "customer_email": customer_email,
        "category": category,
        "priority": priority,
        "summary": summary,
        "assigned_team": assigned_team,
        "status": "open",
        "created_at": datetime.now().isoformat(),
    }
    TICKET_STORE.append(ticket)
    print(f"\n🎫 TICKET CREATED: {ticket_id}")
    print(f"   Team: {assigned_team} | Priority: {priority} | Category: {category}")
    return ticket


def get_all_tickets() -> list:
    return TICKET_STORE
