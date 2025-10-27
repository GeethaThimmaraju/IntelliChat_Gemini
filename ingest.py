
# ingest.py
import os
import uuid
from PyPDF2 import PdfReader
from langchain.text_splitters import RecursiveCharacterTextSplitter
import chromadb
from utils import embed_text

CHROMA_PATH = "chroma_index"
COLLECTION_NAME = "pdfs"

def load_pdf_text(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def get_chroma_client():
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    return client

def get_collection(client):
    # get_or_create_collection is supported by chromadb 0.5+ client
    try:
        collection = client.get_or_create_collection(COLLECTION_NAME)
    except Exception:
        collection = client.create_collection(name=COLLECTION_NAME)
    return collection

def ingest_pdf(pdf_path: str, source_name: str = None):
    if source_name is None:
        source_name = os.path.basename(pdf_path)
    text = load_pdf_text(pdf_path)
    if not text.strip():
        print(f"⚠️ No text extracted from {pdf_path}")
        return

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=200)
    chunks = splitter.split_text(text)

    client = get_chroma_client()
    collection = get_collection(client)

    docs = []
    embs = []
    metas = []
    ids = []
    for i, chunk in enumerate(chunks):
        docs.append(chunk)
        embs.append(embed_text(chunk))
        metas.append({"source": source_name, "chunk": i})
        ids.append(str(uuid.uuid4()))

    # Add to Chroma
    collection.add(documents=docs, embeddings=embs, metadatas=metas, ids=ids)
    print(f"✅ Indexed {len(chunks)} chunks from {source_name}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python ingest.py path/to/file.pdf")
    else:
        ingest_pdf(sys.argv[1])
