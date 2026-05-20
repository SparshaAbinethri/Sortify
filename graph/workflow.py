import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END

from tools.mock_apis import get_customer_info, create_ticket, send_reply, mark_email_read
from tools.memory import get_customer_history, get_similar_issues, save_interaction
from agents.classifier import classify_email, draft_reply
from agents.research_agent import research_customer


class EmailState(TypedDict):
    email: dict
    customer_info: dict
    customer_history: list
    similar_issues: list
    research_insights: dict
    classification: dict
    draft_reply: str
    ticket: dict
    action_taken: str
    skip_reason: Optional[str]


def fetch_customer_node(state):
    print(f"\n👤 [NODE: fetch_customer] {state['email']['from']}")
    customer = get_customer_info(state["email"]["from"])
    print(f"   {'✅ ' + customer['name'] if customer['found'] else '⚠️  Unknown'}")
    return {**state, "customer_info": customer}

def memory_lookup_node(state):
    print(f"\n🧠 [NODE: memory_lookup] Fetching history...")
    history = get_customer_history(state["email"]["from"], limit=3)
    similar = get_similar_issues(state["email"]["body"][:200], limit=3)
    print(f"   {'📚 ' + str(len(history)) + ' past interaction(s)' if history else '🆕 No history'}")
    return {**state, "customer_history": history, "similar_issues": similar}

def research_node(state):
    print(f"\n🔍 [NODE: research] Analyzing context...")
    insights = research_customer(
        state["email"], state["customer_info"],
        state["customer_history"], state["similar_issues"],
    )
    print(f"   Frustration: {insights.get('frustration_level')} | Repeat: {insights.get('repeat_issue')} | Boost: {insights.get('recommended_priority_boost')}")
    return {**state, "research_insights": insights}

def classify_node(state):
    print(f"\n🏷️  [NODE: classify] Classifying...")
    classification = classify_email(
        state["email"], state["customer_info"],
        research_insights=state.get("research_insights", {}),
    )
    insights = state.get("research_insights", {})
    if insights.get("recommended_priority_boost") and classification["priority"] == "medium":
        classification["priority"] = "high"
        print(f"   ⬆️  Priority boosted to HIGH")
    print(f"   {classification['category']} | {classification['priority']} | {classification['assigned_team']}")
    return {**state, "classification": classification}

def create_ticket_node(state):
    print(f"\n🎫 [NODE: create_ticket]")
    cls = state["classification"]
    email = state["email"]
    ticket = create_ticket(
        email_id=email["id"],
        customer_email=email["from"],
        category=cls["category"],
        priority=cls["priority"],
        summary=f"[{cls['category'].upper()}] {email['subject']}",
        assigned_team=cls["assigned_team"],
    )
    return {**state, "ticket": ticket}

def draft_reply_node(state):
    print(f"\n✍️  [NODE: draft_reply]")
    reply = draft_reply(
        state["email"], state["customer_info"], state["classification"],
        research_insights=state.get("research_insights", {}),
        customer_history=state.get("customer_history", []),
    )
    print(f"   {'📵 Spam — no reply' if reply == 'NO_REPLY_NEEDED' else '✅ Reply drafted'}")
    return {**state, "draft_reply": reply}

def save_memory_node(state):
    print(f"\n💾 [NODE: save_memory]")
    if state.get("action_taken") != "spam_ignored":
        save_interaction(
            email=state["email"],
            customer_info=state["customer_info"],
            classification=state["classification"],
            reply=state.get("draft_reply", ""),
            ticket_id=state.get("ticket", {}).get("ticket_id", ""),
        )
    return state

def send_reply_node(state):
    if state.get("draft_reply") == "NO_REPLY_NEEDED":
        print(f"\n📵 [NODE: send_reply] Skipping spam")
        return {**state, "action_taken": "skipped_spam"}
    print(f"\n📤 [NODE: send_reply]")
    result = send_reply(state["email"]["id"], state["draft_reply"])
    if result["success"]:
        mark_email_read(state["email"]["id"])
        return {**state, "action_taken": "replied_and_ticketed"}
    return {**state, "action_taken": "reply_failed"}

def spam_node(state):
    print(f"\n🚫 [NODE: spam]")
    mark_email_read(state["email"]["id"])
    return {**state, "action_taken": "spam_ignored", "skip_reason": "Spam"}

def route_after_classify(state):
    return "spam" if state["classification"]["category"] == "spam" else "create_ticket"


def build_email_agent():
    graph = StateGraph(EmailState)
    graph.add_node("fetch_customer", fetch_customer_node)
    graph.add_node("memory_lookup",  memory_lookup_node)
    graph.add_node("research",       research_node)
    graph.add_node("classify",       classify_node)
    graph.add_node("create_ticket",  create_ticket_node)
    graph.add_node("draft_reply",    draft_reply_node)
    graph.add_node("save_memory",    save_memory_node)
    graph.add_node("send_reply",     send_reply_node)
    graph.add_node("spam",           spam_node)

    graph.set_entry_point("fetch_customer")
    graph.add_edge("fetch_customer", "memory_lookup")
    graph.add_edge("memory_lookup",  "research")
    graph.add_edge("research",       "classify")
    graph.add_conditional_edges("classify", route_after_classify,
                                {"spam": "spam", "create_ticket": "create_ticket"})
    graph.add_edge("create_ticket", "draft_reply")
    graph.add_edge("draft_reply",   "save_memory")
    graph.add_edge("save_memory",   "send_reply")
    graph.add_edge("send_reply",    END)
    graph.add_edge("spam",          END)
    return graph.compile()


def process_email(email):
    agent = build_email_agent()
    print(f"\n{'='*60}\n📧 {email['subject']}\n   From: {email['from']}\n{'='*60}")
    initial_state = EmailState(
        email=email, customer_info={},
        customer_history=[], similar_issues=[], research_insights={},
        classification={}, draft_reply="", ticket={},
        action_taken="", skip_reason=None,
    )
    result = agent.invoke(initial_state)
    print(f"\n DONE | {result['action_taken']}")
    return result