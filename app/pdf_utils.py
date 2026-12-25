from io import BytesIO 
from pypdf import PdfReader

def extract_text_from_pdf(file_content: bytes)->dict:
    """
    Extract text from every page of a pdf file.
    """

    pdf_file=BytesIO(file_content)
    reader=PdfReader(pdf_file)

    if reader.is_encrypted:
        raise ValueError("password-protected PDFs are not supported.")

    extracted_pages=[]

    for page_number,page in enumerate(reader.pages,start=1):
        text=page.extract_text() or ""

        extracted_pages.append({
            "page":page_number,
            "text":text
        })

        full_text="\n\n".join(
            page["text"] for page in extracted_pages

        )

    return{
            "total_pages":len(reader.pages),
            "extracted_text":full_text,
            "pages":extracted_pages
        }