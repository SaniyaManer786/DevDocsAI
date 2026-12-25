from app.chunking import split_text_into_chunks


sample_text ="""
FastAPI is a Python framework.

it is used to build APIs.

RAG helps LLMs retrieve relevant information.
"""

chunks=split_text_into_chunks(sample_text)

for i,chunk in enumerate(chunks):
    print(f"chunk{i+1}:")
    print(chunk)
    print("-------------")
