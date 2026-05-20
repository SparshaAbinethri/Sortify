import json
import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

CLASSIFIER_PROMPT = """You are an email classifier for a SaaS customer support team.

Analyze the email and return ONLY a JSON object:
{
  "category": one of ["technical_bug", "billing", "general_inquiry", "complaint", "spam"],
  "priority": one of ["urgent", "high", "medium", "low"],
  "assigned_team": one of ["engineering", "finance", "support", "none"],
  "sentiment": one of ["angry", "frustrated", "neutral", "positive"],
  "escalate": true or false,
  "reason": "one line explaining classification"
}

Rules:
- technical_bug → engineering
- billing → finance
- general_inquiry → support
- complaint → support (escalate=true if very angry)
- spam → none, low priority
- urgent if: production down, account suspended, data loss
- escalate if: very angry OR repeat issue OR VIP customer
"""

def classify_email(email, customer_info, research_insights={}):
    context = ""
    if research_insights:
        context = f"""
RESEARCH INSIGHTS:
- Repeat customer: {research_insights.get('is_repeat_customer', False)}
- Repeat issue: {research_insights.get('repeat_issue', False)}
- Frustration: {research_insights.get('frustration_level', 'low')}
- Context: {research_insights.get('context_summary', '')}
"""
    user_message = f"""
EMAIL:
From: {email['from']}
Subject: {email['subject']}
Body: {email['body']}

CUSTOMER INFO:
{json.dumps(customer_info, indent=2)}
{context}
Classify this email.
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": CLASSIFIER_PROMPT},
            {"role": "user", "content": user_message},
        ],
        response_format={"type": "json_object"},
    )
    try:
        return json.loads(response.choices[0].message.content)
    except Exception:
        return {
            "category": "general_inquiry",
            "priority": "medium",
            "assigned_team": "support",
            "sentiment": "neutral",
            "escalate": False,
            "reason": "Parse error — default",
        }

def draft_reply(email, customer_info, classification, research_insights={}, customer_history=[]):
    history_context = ""
    if customer_history:
        history_context = "\nPAST INTERACTIONS:\n" + "\n".join([
            f"- [{h['timestamp'][:10]}] {h['subject']} ({h['category']})"
            for h in customer_history[:3]
        ])

    insights_context = ""
    if research_insights:
        insights_context = f"""
TONE GUIDANCE:
- Frustration: {research_insights.get('frustration_level', 'low')}
- Tone: {research_insights.get('suggested_tone', 'professional')}
- Repeat issue: {research_insights.get('repeat_issue', False)}
"""

    prompt = f"""You are a helpful customer support agent. Write a professional reply.

EMAIL:
From: {email['from']}
Subject: {email['subject']}
Body: {email['body']}

CUSTOMER:
- Name: {customer_info.get('name', 'Valued Customer')}
- Plan: {customer_info.get('plan', 'Unknown')}
- Status: {customer_info.get('status', 'Unknown')}
{history_context}
{insights_context}
CLASSIFICATION:
- Category: {classification['category']}
- Priority: {classification['priority']}
- Team: {classification['assigned_team']}

INSTRUCTIONS:
- Address by name
- If repeat issue: acknowledge frustration explicitly
- Tell them which team handles it
- Give realistic timeline
- If spam: return exactly "NO_REPLY_NEEDED"
- Under 150 words
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content.strip()