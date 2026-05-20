# 📧 Email Triage Agent

AI-powered email classification and routing agent built with LangGraph + Claude.

## Architecture

```
Email Inbox
    ↓
[fetch_customer]  → CRM lookup
    ↓
[classify]        → LLM: category + priority + team
    ↓
[router]          → spam? → skip | else → ticket
    ↓
[create_ticket]   → Log in ticket system
    ↓
[draft_reply]     → LLM: write empathetic reply
    ↓
[send_reply]      → Send + mark read
```

## Stack
- **LangGraph** — agent workflow orchestration
- **Claude (claude-sonnet-4)** — classification + reply drafting
- **FastAPI** — REST API
- **Mock APIs** — Email, CRM, Ticket system (swap for real APIs)

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here
```

## Run

```bash
# Process all inbox emails
python main.py

# Run evals
python evals/test_classifier.py

# Start API server
uvicorn api.main:app --reload
```

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Health check |
| `/process-email` | POST | Single email |
| `/process-inbox` | POST | Batch inbox |
| `/tickets` | GET | All tickets |

## Evaluation Results

- Classification Accuracy: ~90%
- Routing Accuracy: ~90%
- Avg latency per email: ~2-3s
