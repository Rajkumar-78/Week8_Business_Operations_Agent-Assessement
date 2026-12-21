from .db import init_db
from .agent import run_agent

if __name__ == "__main__":
    init_db()
    goals = [
        "What were March sales and what is 12% of that?",
        "Search the knowledge base for the travel policy",
        "Draft an email to finance@example.com about March sales"
    ]
    for goal in goals:
        print("\nGOAL:", goal)
        result = run_agent(goal, user_id="terminal-demo")
        print("Final:", result["answer"])
