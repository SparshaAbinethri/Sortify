import json
import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def research_customer(email, customer_info, history, similar_issues):
    if not history and not similar_issues:
        return {
            "is_repeat_customer": False,
            "repeat_issue": False,
            "frustration_level": "low",
            "recommended_priority_boost": False,
            "context_summary": "New customer — no history found.",
            "suggested_tone": "welcoming and helpful",
        }

    history_text = "\n".join([
        f"- [{h['timestamp'][:10]}] {h['subject']} | {h['category']} | {h['sentiment']}"
        for h in history
    ]) if history else "No previous interactions"

    prompt = f"""You are a customer research analyst. Analyze this customer's history.

CURRENT EMAIL:
From: {email['from']}
Subject: {email['subject']}
Body: {email['body'][:300]}

CUSTOMER INFO:
{json.dumps(customer_info, indent=2)}

PAST INTERACTIONS:
{history_text}

Return ONLY a JSON object:
{{
  "is_repeat_customer": true/false,
  "repeat_issue": true/false,
  "frustration_level": "low/medium/high/critical",
  "recommended_priority_boost": true/false,
  "context_summary": "2-3 sentences about this customer",
  "suggested_tone": "what tone to use in reply"
}}"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    try:
        return json.loads(response.choices[0].message.content)
    except Exception:
        return {
            "is_repeat_customer": len(history) > 0,
            "repeat_issue": False,
            "frustration_level": "medium",
            "recommended_priority_boost": False,
            "context_summary": "Could not analyze history.",
            "suggested_tone": "professional and empathetic",
        }