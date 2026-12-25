from app.vector_store import(
    create_vector_store,
    search_similar_chunks

)

chunks =[
       "FastAPI is used to create APIs.",
    "Python is a programming language.",
    "RAG retrieves relevant information from documents.",
    "FAISS is used for vector similarity search."
]

index=create_vector_store(chunks)

query="what is RAG?"

results=search_similar_chunks(
    query,
    chunks,
    index,
    top_k=2
)

print("search results:")

for result in results:
    print(result)