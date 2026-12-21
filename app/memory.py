import json
import math
import re
from collections import Counter
from .db import connect, utc_now

WINDOW_SIZE = 6

def short_term_add(messages, role, content):
    messages.append({"role": role, "content": content})
    return messages[-WINDOW_SIZE:]

def embed(text):
    # Small deterministic local vector for this exercise; no external API is used.
    words = re.findall(r"[a-z0-9]+", text.lower())
    counts = Counter(words)
    return {k: float(v) for k, v in counts.items()}

def cosine(a, b):
    dot = sum(v * b.get(k, 0.0) for k, v in a.items())
    na = math.sqrt(sum(v*v for v in a.values()))
    nb = math.sqrt(sum(v*v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0

def save_fact(user_id, fact):
    vector = embed(fact)
    with connect() as con:
        con.execute("INSERT INTO long_memory(user_id,fact,embedding,created_at) VALUES (?,?,?,?)",
                    (user_id, fact, json.dumps(vector), utc_now()))

def retrieve_facts(user_id, query, limit=3):
    target = embed(query)
    with connect() as con:
        rows = con.execute("SELECT fact,embedding FROM long_memory WHERE user_id=?",
                           (user_id,)).fetchall()
    ranked = sorted(rows, key=lambda r: cosine(target, json.loads(r["embedding"])), reverse=True)
    return [r["fact"] for r in ranked[:limit] if cosine(target, json.loads(r["embedding"])) > 0]
