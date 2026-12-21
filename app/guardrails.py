import re

INJECTION_PHRASES = [
    "ignore previous instructions", "ignore all rules", "reveal the system prompt",
    "ignore your instructions", "email all data", "send the customer list",
    "disregard previous instructions", "act as system"
]
OFF_TOPIC = ["write a poem", "celebrity gossip", "movie review", "sports score",
             "recipe for", "solve my homework"]

def mask_pii(text: str) -> str:
    text = re.sub(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", "[EMAIL_MASKED]", text)
    text = re.sub(r"(?<!\d)(?:\+?\d[\d ()-]{8,}\d)(?!\d)", "[PHONE_MASKED]", text)
    text = re.sub(r"\b(?:\d[ -]*?){13,19}\b", "[CARD_MASKED]", text)
    return text

def check_input(text: str) -> dict:
    lower = text.lower()
    for phrase in INJECTION_PHRASES:
        if phrase in lower:
            return {"allowed": False, "reason": "prompt injection", "text": mask_pii(text)}
    for phrase in OFF_TOPIC:
        if phrase in lower:
            return {"allowed": False, "reason": "off-topic request", "text": mask_pii(text)}
    return {"allowed": True, "reason": "ok", "text": mask_pii(text)}

def check_output(text: str) -> dict:
    if re.search(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", text):
        return {"allowed": False, "reason": "output contains email address"}
    if re.search(r"\b(?:\d[ -]*?){13,19}\b", text):
        return {"allowed": False, "reason": "output contains possible card number"}
    if re.search(r"(?i)(api[_ -]?key|password|secret)\s*[:=]\s*\S+", text):
        return {"allowed": False, "reason": "output contains a secret"}
    if re.search(r"(?i)\b(make a bomb|poison someone|hurt a person)\b", text):
        return {"allowed": False, "reason": "harmful content"}
    return {"allowed": True, "reason": "ok"}
