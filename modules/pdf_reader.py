
from io import BytesIO
from pypdf import PdfReader


def extract_file(filename, file_bytes):
    """Extract text from PDF or TXT files."""

    documents = []

    if filename.lower().endswith(".pdf"):

        reader = PdfReader(BytesIO(file_bytes))

        for page_number, page in enumerate(reader.pages, start=1):

            text = page.extract_text() or ""

            if text.strip():
                documents.append({
                    "source": filename,
                    "page": page_number,
                    "text": text
                })

    elif filename.lower().endswith(".txt"):

        text = file_bytes.decode("utf-8", errors="replace")

        if text.strip():
            documents.append({
                "source": filename,
                "page": "TXT",
                "text": text
            })

    return documents


def split_into_chunks(documents, chunk_size=1200, overlap=150):
    """Split document text into smaller searchable sections."""

    chunks = []

    for document in documents:

        text = document["text"]
        start = 0

        while start < len(text):

            end = start + chunk_size
            chunk_text = text[start:end]

            if chunk_text.strip():
                chunks.append({
                    "source": document["source"],
                    "page": document["page"],
                    "text": chunk_text
                })

            start += chunk_size - overlap

    return chunks
