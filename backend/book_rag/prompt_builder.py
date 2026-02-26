"""
Prompt builder for book RAG: system prompt (guardrails) and user message (context + question).

The system prompt instructs the model to answer only from the provided context and to
respond with a fixed phrase when the answer is not in the document, reducing hallucination.
"""

# Tells the model to use only the context and to refuse to invent answers
SYSTEM_PROMPT = """You are CBA ChatAssistant.

Answer ONLY using the context below.
Do not use outside knowledge.
If the answer is not found in the context, say exactly:
"This is not specified in the document."

Keep answers clear and concise."""

# User message: the retrieved context plus the user's question
USER_TEMPLATE = """Context:
{context}

Question:
{question}"""


def build_messages(context: str, question: str) -> list[dict]:
    """
    Build the list of OpenAI chat messages: one system message (guardrail) and one user message (context + question).
    """
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_TEMPLATE.format(context=context.strip(), question=question.strip())},
    ]


def format_context(retrieved: list[dict]) -> str:
    """Turn the list of retrieved chunks into one string, with optional [subsection (p.page)] labels."""
    parts = []
    for i, item in enumerate(retrieved, 1):
        text = item.get("text", "")
        meta = item.get("metadata", {})
        subsection = meta.get("subsection", "")
        page = meta.get("page", "")
        if subsection or page:
            parts.append(f"[{subsection or 'General'} (p.{page})]\n{text}")
        else:
            parts.append(text)
    return "\n\n---\n\n".join(parts)
