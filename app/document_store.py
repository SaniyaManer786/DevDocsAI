# document_store={}


# def save_document(document_id,chunks,index):
#     document_store[document_id]={
#         "chunks":chunks,
#         "index":index
#     }


# def get_document(document_id):
#     return document_store.get(document_id)



import json
from pathlib import Path

from app.vector_store import (
    save_vector_store,
    load_vector_store
)

STORAGE_DIR = Path("storage")
STORAGE_DIR.mkdir(exist_ok=True)

document_store = {}


def save_document(document_id, chunks, index):

    index_path = STORAGE_DIR / f"{document_id}.index"
    metadata_path = STORAGE_DIR / f"{document_id}.json"

    save_vector_store(index, index_path)

    metadata = {
        "document_id": document_id,
        "chunks": chunks
    }

    metadata_path.write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8"
    )

    document_store[document_id] = {
        "chunks": chunks,
        "index": index
    }


def get_document(document_id):
    return document_store.get(document_id)


def load_all_documents():

    for metadata_path in STORAGE_DIR.glob("*.json"):

        metadata = json.loads(
            metadata_path.read_text(encoding="utf-8")
        )

        document_id = metadata["document_id"]

        index_path = STORAGE_DIR / f"{document_id}.index"

        if not index_path.exists():
            continue

        index = load_vector_store(index_path)

        document_store[document_id] = {
            "chunks": metadata["chunks"],
            "index": index
        }


def list_documents():
    documents = []

    for document_id, data in document_store.items():
        documents.append({
            "document_id": document_id,
            "total_chunks": len(data["chunks"])
        })

    return documents


def delete_document(document_id):

    if document_id not in document_store:
        return False

    # Remove document from memory
    del document_store[document_id]

    # Remove saved files
    index_path = STORAGE_DIR / f"{document_id}.index"
    metadata_path = STORAGE_DIR / f"{document_id}.json"

    if index_path.exists():
        index_path.unlink()

    if metadata_path.exists():
        metadata_path.unlink()

    return True


