from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import tempfile
import os
from rag import RAGPipeline
from db_agent import MongoDBAgent
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="RAG Chatbot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

rag = RAGPipeline()

db_agent = None
if os.getenv("MONGODB_URI"):
    try:
        db_agent = MongoDBAgent()
        print("MongoDB connected successfully")
    except Exception as e:
        print(f"MongoDB connection failed: {e}")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"detail": str(exc)})


class QuestionRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/documents")
def get_documents():
    return {"documents": rag.get_documents()}


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        chunks = rag.load_document(tmp_path, file.filename)
        return {
            "message": f"'{file.filename}' processed successfully",
            "chunks": chunks
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        os.unlink(tmp_path)


@app.post("/chat")
def chat(request: QuestionRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    return rag.query(request.question)


@app.post("/clear")
def clear_documents():
    rag.clear()
    return {"message": "All documents cleared"}


# ── MongoDB DB Chat Routes ─────────────────────────────────────────────
@app.get("/db/overview")
def db_overview():
    if not db_agent:
        raise HTTPException(status_code=503, detail="MongoDB not connected. Add MONGODB_URI to .env")
    return db_agent.get_overview()


@app.get("/db/collections")
def db_collections():
    if not db_agent:
        raise HTTPException(status_code=503, detail="MongoDB not connected.")
    return {"collections": db_agent.get_collections()}


@app.post("/db/chat")
def db_chat(request: QuestionRequest):
    if not db_agent:
        raise HTTPException(status_code=503, detail="MongoDB not connected. Add MONGODB_URI to .env")
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    return db_agent.chat(request.question)
