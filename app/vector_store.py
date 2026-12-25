import re
import faiss
import numpy as np
from pathlib import Path

from app.embeddings import generate_embeddings


def create_vector_store(chunks: list[str]):
    

    embeddings=generate_embeddings(chunks)

    embeddings=np.asarray(
        embeddings,
        dtype="float32"
    )
    dimension=embeddings.shape[1]

    index=faiss.IndexFlat(dimension)

    index.add(embeddings)
    return index
def search_similar_chunks(
        query: str,
        chunks: list[str],
        index,
        top_k: int = 3
):
    # Step 1: Semantic search using FAISS
    query_embedding = generate_embeddings([query])

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    distances, indices = index.search(
        query_embedding,
        min(top_k, len(chunks))
    )

    # Step 2: Prepare query keywords
    stop_words = {
        "what", "is", "the", "a", "an",
        "of", "in", "on", "about", "tell",
        "me", "give", "show", "explain"
    }

    query_words = [
        word for word in re.findall(r"[a-z0-9]+", query.lower())
        if word not in stop_words
    ]

    # Step 3: Find chunks containing query keywords
    lexical_scores = []

    for i, chunk in enumerate(chunks):

        normalized_chunk = re.sub(
            r"[^a-z0-9]",
            "",
            chunk.lower()
        )

        score = sum(
            1 for word in query_words
            if word in normalized_chunk
        )

        if score > 0:
            lexical_scores.append((i, score))

    # Step 4: Sort keyword matches by relevance
    lexical_scores.sort(
        key=lambda item: item[1],
        reverse=True
    )

    results = []
    selected_indices = set()

    # Add keyword matches first
    for idx, score in lexical_scores:

        if idx not in selected_indices:
            results.append(chunks[idx])
            selected_indices.add(idx)

        if len(results) >= top_k:
            return results

    # Step 5: Add remaining FAISS results
    for idx in indices[0]:

        if 0 <= idx < len(chunks) and idx not in selected_indices:
            results.append(chunks[idx])
            selected_indices.add(idx)

        if len(results) >= top_k:
            break

    return results

def save_vector_store(index,file_path):
    faiss.write_index(index,str(file_path))


def load_vector_store(file_path):
    return faiss.read_index(str(file_path))