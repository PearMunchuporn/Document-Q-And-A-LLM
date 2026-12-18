import json
import uuid

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from llm import stream_answer
from pdf_reader import read_pdf
from retrieval import Index, build_index, search

app = FastAPI(title="PDF Q&A")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


documents: dict[str, Index] = {}


class AskRequest(BaseModel):
    document_id: str
    question: str = Field(min_length=1)
    top_k: int = Field(default=2, ge=1, le=4)


@app.post("/upload")
def upload(file: UploadFile = File(...)) -> dict:
    """Read a PDF, index it, and return an id to use with /ask."""
    pdf_bytes = file.file.read()

    try:
        pages = read_pdf(pdf_bytes)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read this file as a PDF.")

    try:
        index = build_index(pages)
    except ValueError as error:  # no text found (for example a scanned PDF)
        raise HTTPException(status_code=400, detail=str(error))
    except RuntimeError as error:  # Ollama problem
        raise HTTPException(status_code=503, detail=str(error))

    document_id = uuid.uuid4().hex
    documents[document_id] = index
    return {"document_id": document_id, "page_count": len(index.pages)}


def line(data: dict) -> str:
    """One JSON object per line (NDJSON), easy to read as a stream."""
    return json.dumps(data) + "\n"


@app.post("/ask")
def ask(request: AskRequest) -> StreamingResponse:
    """Find the relevant pages, then stream the answer."""
    index = documents.get(request.document_id)
    if index is None:
        raise HTTPException(status_code=404, detail="Unknown document_id. Upload the PDF again.")

    try:
        found = search(index, request.question, request.top_k)
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error))

    def events():
        yield line({"type": "sources", "sources": found})
        try:
            for piece in stream_answer(request.question, found):
                yield line({"type": "token", "text": piece})
        except RuntimeError as error:
            yield line({"type": "error", "message": str(error)})

    return StreamingResponse(events(), media_type="application/x-ndjson")