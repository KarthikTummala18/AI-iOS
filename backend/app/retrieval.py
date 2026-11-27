import re
from collections import Counter
from .db import connect

STOPWORDS = {"the","a","an","and","or","is","are","of","to","in","on","for","with","what","when","where","how","does","do"}

def terms(text):
    return [w.lower() for w in re.findall(r"[a-zA-Z0-9]+", text) if w.lower() not in STOPWORDS]

def retrieve(question, document_ids=None, limit=6):
    query_terms = Counter(terms(question))
    if not query_terms:
        return []
    sql = """SELECT c.document_id, c.page_number, c.content, d.filename
             FROM chunks c JOIN documents d ON d.id = c.document_id"""
    params = []
    if document_ids:
        placeholders = ",".join("?" for _ in document_ids)
        sql += f" WHERE c.document_id IN ({placeholders})"
        params.extend(document_ids)
    with connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    scored = []
    for row in rows:
        counts = Counter(terms(row["content"]))
        score = sum(query_terms[t] * counts[t] for t in query_terms)
        if score:
            scored.append((score, dict(row)))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [row for _, row in scored[:limit]]
