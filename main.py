import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tools.mock_apis import read_emails, get_all_tickets
from graph.workflow import process_email


def run_agent():
    print("\n" + "🤖 EMAIL AGENT STARTING ".center(60, "="))
    print("Checking inbox for unread emails...\n")

    emails = read_emails(limit=10)

    if not emails:
        print("📭 No unread emails found.")
        return

    print(f"📬 Found {len(emails)} unread email(s)\n")

    results = []
    for email in emails:
        result = process_email(email)
        results.append(result)

    # Summary
    print("\n" + "📊 SUMMARY ".center(60, "="))
    print(f"Total processed : {len(results)}")
    
    action_counts = {}
    for r in results:
        action = r.get("action_taken", "unknown")
        action_counts[action] = action_counts.get(action, 0) + 1

    for action, count in action_counts.items():
        print(f"  {action}: {count}")

    # Tickets created
    tickets = get_all_tickets()
    print(f"\n🎫 Tickets created: {len(tickets)}")
    for t in tickets:
        print(f"  [{t['ticket_id']}] {t['category']} | {t['priority']} | {t['assigned_team']} team")
        print(f"    → {t['summary']}")

    print("\n" + "="*60)


if __name__ == "__main__":
    run_agent()
