from app.rag import answer_question
from app.chunking import split_text_into_chunks
from app.vector_store import create_vector_store

sample_text="""
   
FastAPI is a Python framework used to build APIs.
RAG stands for Retrieval Augmented Generation.
RAG helps language models retrieve relevant information
from external documents before generating answers.
FAISS is used for similarity search.
"""

chunks=split_text_into_chunks(sample_text)

index=create_vector_store(chunks)

question="what is RAG?"

answer=answer_question(question,chunks,index)

print("\nQuestion:",question)
print("\nAnswer:",answer)
