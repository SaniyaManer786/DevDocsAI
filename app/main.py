from pathlib import Path
from uuid import uuid4
from app.chunking import split_text_into_chunks
from app.vector_store import create_vector_store
from app.document_store import save_document ,get_document, load_all_documents,list_documents,delete_document
from app.rag import answer_question

from fastapi import(
    FastAPI,
    HTTPException,
    UploadFile,
    File
)

from pydantic import BaseModel,Field
from app.llm import generate_response
from app.pdf_utils import extract_text_from_pdf



class DocumentQuestionRequest(BaseModel):
    document_id: str
    question: str=Field(min_length=1,max_length=4000)

app=FastAPI(
    title="DevDocs AI",
    description="Technical Documentation Assistant using LLM and Rag",
    version="1.0.0"
)

@app.on_event("startup")
def startup_event():
    load_all_documents()

UPLOAD_DIR=Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


class QuestionRequest(BaseModel):
    question: str=Field(
        ...,
        min_length=1,
        max_length=4000
    )


@app.get("/")
def home():
    return{
        "message":"welcome to DevDocs AI",
        "status":"running"
    }


@app.post("/ask")
def ask_question(request:QuestionRequest):

    try:
        answer=generate_response(request.question)
        return{
            "question":request.question,
            "answer":answer,
            "model":"Groq"
        }
    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"LLM request failed:{str(e)}"
        )



@app.post("/upload-pdf")
async def upload_pdf(file:UploadFile=File(...)):

    if not file.filename or Path(file.filename).suffix.lower()!=".pdf":
        raise HTTPException(
            status_code=400,
            detail="only PDF files are allowed."
        )
    file_content=await file.read()

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="uploaded file is empty."
        )

    MAX_FILE_SIZE = 10 * 1024 * 1024
   
    if len(file_content) > MAX_FILE_SIZE:
           raise HTTPException(
               status_code=413,
               detail="PDF file size must be less than 10 MB."
           )

    if not file_content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file does not appear to be a valid pdf."
        )
    try:
        result=extract_text_from_pdf(file_content)

     
        if not result["extracted_text"].strip():
            raise HTTPException(
                status_code=400,
                detail="NO readable text found in pdf"
            )

        chunks=split_text_into_chunks(
        result["extracted_text"]
    )
        
        if not chunks:
          raise HTTPException(
            status_code=400,
            detail="no readable text found in PDF."
        )


        index=create_vector_store(chunks)

        document_id=str(uuid4())

        save_document(document_id,chunks,index)

        saved_filename=f"{uuid4().hex}.pdf"
        file_path=UPLOAD_DIR/saved_filename
        file_path.write_bytes(file_content)

        return {
            "message": "PDF uploaded and processed successfully.",
            "document_id": document_id,
            "original_filename": Path(file.filename).name,
            "saved_filename": saved_filename,
            "total_pages": result["total_pages"],
            "character_count": len(result["extracted_text"]),
            "total_chunks": len(chunks),
            "extracted_text": result["extracted_text"],
            "pages": result["pages"]
        }
    
    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"PDF processing failed: {str(error)}"
        )


@app.post("/ask-document")
def ask_document(request: DocumentQuestionRequest):

    document = get_document(request.document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found. Please upload the PDF again."
        )

    try:
        result = answer_question(
            request.question,
            document["chunks"],
            document["index"],
            top_k=3
        )

        return {
            "document_id": request.document_id,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Question answering failed: {str(error)}"
        )



@app.get("/documents")
def get_all_documents():

    documents = list_documents()

    return {
        "total_documents": len(documents),
        "documents": documents
    }


@app.delete("/documents/{document_id}")
def remove_document(document_id: str):

    deleted = delete_document(document_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "message": "Document deleted successfully",
        "document_id": document_id
    }