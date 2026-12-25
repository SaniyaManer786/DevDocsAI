from app.embeddings import generate_embeddings



texts=[
    "FastAPI is a Python web framework.",
    "Python is used for backend development",
    "RAG retrives information from documents."
]

vectors=generate_embeddings(texts)

print("Embedding shape:",vectors.shape)
print("first embedding:")
print(vectors[0])