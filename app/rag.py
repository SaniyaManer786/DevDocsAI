from app.vector_store import search_similar_chunks
from app.llm import generate_response

from app.vector_store import search_similar_chunks
from app.llm import generate_response


def answer_question(
    question: str,
    chunks: list[str],
    index,
    top_k: int = 3
):

    relevant_chunks = search_similar_chunks(
        question,
        chunks,
        index,
        top_k=top_k
    )

    if not relevant_chunks:
        return {
            "answer": "The document does not contain enough information to answer this question.",
            "sources": []
        }

    context = "\n\n".join(relevant_chunks)

    prompt = f"""
You are DevDocs AI, a technical documentation assistant.

Answer the question using ONLY the information in the context.

Rules:
1. Do not invent information.
2. If the answer is not available, say:
   "The document does not contain enough information to answer this question."
3. Give clear and simple answers.
4. Use bullet points when listing multiple items.
5. Do not use outside knowledge.

Context:
{context}

Question:
{question}

Answer:
"""

    answer = generate_response(prompt)

    return {
        "answer": answer,
        "sources": relevant_chunks
    }