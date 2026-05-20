import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.classifier import classify_email
from tools.mock_apis import get_customer_info

# Ground truth — expected classifications
TEST_CASES = [
    {
        "email": {
            "id": "test_001",
            "from": "john.doe@gmail.com",
            "subject": "Can't login to my account",
            "body": "Hi, I've been trying to login for 2 days. It keeps saying invalid credentials.",
        },
        "expected_category": "technical_bug",
        "expected_team": "engineering",
    },
    {
        "email": {
            "id": "test_002",
            "from": "sarah.k@yahoo.com",
            "subject": "Wrong charge on my bill",
            "body": "I was charged $99 but my plan is $49/month. Need a refund.",
        },
        "expected_category": "billing",
        "expected_team": "finance",
    },
    {
        "email": {
            "id": "test_003",
            "from": "mike.t@company.com",
            "subject": "How do I export data?",
            "body": "Quick question — where is the data export option in settings?",
        },
        "expected_category": "general_inquiry",
        "expected_team": "support",
    },
    {
        "email": {
            "id": "test_004",
            "from": "angry.customer@gmail.com",
            "subject": "WORST SERVICE EVER",
            "body": "Account suspended without warning. 3 year customer. This is outrageous!",
        },
        "expected_category": "complaint",
        "expected_team": "support",
    },
    {
        "email": {
            "id": "test_005",
            "from": "promo@spamsite.com",
            "subject": "You won $1,000,000!!!",
            "body": "Click here to claim your prize. Limited time!!!",
        },
        "expected_category": "spam",
        "expected_team": "none",
    },
]


def run_evals():
    print("\n" + "🧪 RUNNING EVALS ".center(60, "="))

    correct_category = 0
    correct_team = 0
    total = len(TEST_CASES)

    for i, test in enumerate(TEST_CASES):
        print(f"\nTest {i+1}/{total}: {test['email']['subject'][:40]}")

        customer = get_customer_info(test["email"]["from"])
        result = classify_email(test["email"], customer)

        cat_ok = result["category"] == test["expected_category"]
        team_ok = result["assigned_team"] == test["expected_team"]

        if cat_ok:
            correct_category += 1
        if team_ok:
            correct_team += 1

        status = "✅" if (cat_ok and team_ok) else "❌"
        print(f"  {status} Category: {result['category']} (expected: {test['expected_category']}) {'✓' if cat_ok else '✗'}")
        print(f"     Team    : {result['assigned_team']} (expected: {test['expected_team']}) {'✓' if team_ok else '✗'}")

    # Results
    cat_acc = (correct_category / total) * 100
    team_acc = (correct_team / total) * 100

    print("\n" + "EVAL RESULTS ".center(60, "="))
    print(f"  Category Accuracy : {correct_category}/{total} = {cat_acc:.1f}%")
    print(f"  Routing Accuracy  : {correct_team}/{total} = {team_acc:.1f}%")

    if cat_acc >= 80 and team_acc >= 80:
        print("\n  PASS — Agent is performing well!")
    else:
        print("\n  NEEDS IMPROVEMENT — Check classifier prompt")

    print("=" * 60)
    return {"category_accuracy": cat_acc, "routing_accuracy": team_acc}


if __name__ == "__main__":
    run_evals()
