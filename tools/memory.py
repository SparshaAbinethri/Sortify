import os
import json
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

import chromadb
from chromadb.utils import embedding_functions

MEMORY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "memory_store")

def get_collection():
    client = chromadb.PersistentClient(path=MEMORY_DIR)
    ef = embedding_functions.DefaultEmbeddingFunction()
    return client.get_or_create_collection(
        name="email_history",
        embedding_function=ef,
    )

def save_interaction(email, customer_info, classification, reply, ticket_id=""):
    collection = get_collection()
    memory_text = f"""
Customer: {customer_info.get('name', 'Unknown')} ({email['from']})
Subject: {email['subject']}
Issue: {email['body'][:300]}
Category: {classification.get('category', 'unknown')}
Priority: {classification.get('priority', 'medium')}
Resolution: Ticket {ticket_id} created, reply sent.
Sentiment: {classification.get('sentiment', 'neutral')}
""".strip()

    metadata = {
        "customer_email": email["from"],
        "customer_name": customer_info.get("name", "Unknown"),
        "category": classification.get("category", "unknown"),
        "priority": classification.get("priority", "medium"),
        "sentiment": classification.get("sentiment", "neutral"),
        "ticket_id": ticket_id,
        "timestamp": datetime.now().isoformat(),
        "subject": email["subject"],
    }
    doc_id = f"{email['id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    collection.add(documents=[memory_text], metadatas=[metadata], ids=[doc_id])
    print(f"   🧠 [MEMORY] Saved interaction for {email['from']}")

def get_customer_history(customer_email, limit=3):
    collection = get_collection()
    if collection.count() == 0:
        return []
    try:
        results = collection.query(
            query_texts=[f"customer email {customer_email}"],
            n_results=min(limit, collection.count()),
            where={"customer_email": customer_email},
        )
        if not results["documents"] or not results["documents"][0]:
            return []
        return [
            {
                "text": doc,
                "category": meta.get("category"),
                "priority": meta.get("priority"),
                "sentiment": meta.get("sentiment"),
                "timestamp": meta.get("timestamp"),
                "subject": meta.get("subject"),
                "ticket_id": meta.get("ticket_id"),
            }
            for doc, meta in zip(results["documents"][0], results["metadatas"][0])
        ]
    except Exception:
        return []

def get_similar_issues(issue_text, limit=3):
    collection = get_collection()
    if collection.count() == 0:
        return []
    try:
        results = collection.query(
            query_texts=[issue_text],
            n_results=min(limit, collection.count()),
        )
        if not results["documents"] or not results["documents"][0]:
            return []
        return [
            {
                "text": doc,
                "category": meta.get("category"),
                "customer": meta.get("customer_name"),
                "timestamp": meta.get("timestamp"),
            }
            for doc, meta in zip(results["documents"][0], results["metadatas"][0])
        ]
    except Exception:
        return []

def get_memory_stats():
    return {"total_interactions": get_collection().count()}

def clear_memory():
    client = chromadb.PersistentClient(path=MEMORY_DIR)
    client.delete_collection("email_history")
    print(" Memory cleared!")