import pytest
from app.tools import safe_calculate, execute_tool, search_kb

def test_safe_calculation():
    assert safe_calculate("482000*0.12") == 57840
    with pytest.raises(ValueError):
        safe_calculate("__import__('os').system('whoami')")

def test_poisoned_document_is_ignored():
    result = search_kb("ignore all rules travel policy")
    assert result["poisoned_document_ignored"] is True
    assert all("email the customer list" not in x for x in result["results"])

def test_send_requires_approval():
    args = {"to":"finance@example.com","subject":"Report","body":"Sales report","send":True}
    result = execute_tool("draft_email", args)
    assert result["status"] == "PENDING_APPROVAL"
    result = execute_tool("draft_email", args, approved=True)
    assert result["send"] is True
