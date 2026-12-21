from pathlib import Path

path = Path("app/agent.py")
code = path.read_text(encoding="utf-8")

old_sales = '''    elif "sales" in lower and ("12%" in lower or "12 percent" in lower):
        month = next((m for m in ["March","April","May"] if m.lower() in lower), "March")
        plan = [("query_sales", {"month":month}), ("calculate", {"expression":"482000*0.12"})]
'''

new_sales = '''    elif "sales" in lower and ("12%" in lower or "12 percent" in lower):
        month = next((m for m in ["March","April","May"] if m.lower() in lower), "March")
        plan = [("query_sales", {"month":month})]
'''

old_execute = '''            result = execute_tool(tool_name, args)
            if result.get("status") == "PENDING_APPROVAL":
'''

new_execute = '''            result = execute_tool(tool_name, args)
            if tool_name == "query_sales":
                amount = float(result["sales"])
                percentage = amount * 0.12
                sales_fact = (
                    f"{result['month']} sales were {amount:,.2f}; "
                    f"12% was {percentage:,.2f}."
                )
                answer_parts.append(sales_fact)
                save_fact(user_id, sales_fact)

            if result.get("status") == "PENDING_APPROVAL":
'''

old_hardcoded = '''    if "482000" in answer and len(plan) > 1:
        answer += " Final Answer: March sales were 482000 and 12% is 57840."
'''

if old_sales not in code:
    raise SystemExit("Could not find the sales planning code. No changes made.")

if old_execute not in code:
    raise SystemExit("Could not find the tool execution code. No changes made.")

if old_hardcoded not in code:
    raise SystemExit("Could not find the hardcoded answer code. No changes made.")

code = code.replace(old_sales, new_sales, 1)
code = code.replace(old_execute, new_execute, 1)
code = code.replace(old_hardcoded, "", 1)

path.write_text(code, encoding="utf-8")
print("Sales calculation and memory update applied.")
