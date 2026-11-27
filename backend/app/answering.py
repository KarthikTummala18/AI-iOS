from .config import OPENAI_API_KEY, OPENAI_MODEL

def generate_answer(question, contexts):
    if not contexts:
        return "I couldn't find relevant information in the selected documents."
    context = "\\n\\n".join(
        f"[{c['filename']}, page {c['page_number']}] {c['content']}" for c in contexts
    )
    if OPENAI_API_KEY:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        result = client.chat.completions.create(
            model=OPENAI_MODEL,
            temperature=0.2,
            messages=[
                {"role": "system", "content": "Answer only from the supplied document excerpts. If the answer is absent, say so. Cite sources as [filename, page N]."},
                {"role": "user", "content": f"Question: {question}\\n\\nExcerpts:\\n{context}"}
            ],
        )
        return result.choices[0].message.content or "No answer generated."
    excerpts = "\\n\\n".join(
        f"- {c['content'][:650]} [{c['filename']}, page {c['page_number']}]" for c in contexts[:4]
    )
    return "OPENAI_API_KEY is not configured. Relevant excerpts:\\n\\n" + excerpts
