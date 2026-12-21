from pathlib import Path

path = Path("app/agent.py")
code = path.read_text(encoding="utf-8")

old = '                answer_parts.append(str(result))\n'
new = '                if tool_name != "query_sales":\n                    answer_parts.append(str(result))\n'

if code.count(old) != 1:
    raise SystemExit("Expected code line not found exactly once. No changes made.")

path.write_text(code.replace(old, new, 1), encoding="utf-8")
print("Extra sales output removed.")
