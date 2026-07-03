# RAG Chatbot

Chat with your PDF documents using AI. Upload any PDF and ask questions — the bot finds relevant sections and answers accurately using Claude AI.

## Features

- Upload multiple PDF documents
- Ask questions in plain English
- Answers with source references and page numbers
- Clean chat interface
- FastAPI backend + Streamlit frontend

## Tech Stack

- **Backend:** FastAPI, LangChain, FAISS, Sentence Transformers
- **Frontend:** Streamlit
- **AI:** Claude API (Anthropic)
- **Embeddings:** all-MiniLM-L6-v2 (runs locally)

## Setup

### 1. Get Claude API Key
Sign up at https://console.anthropic.com and create an API key.

### 2. Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Add your API key to .env file

uvicorn main:app --reload
```

### 3. Frontend Setup (new terminal)
```bash
cd frontend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

streamlit run app.py
```

### 4. Open in browser
- Frontend: http://localhost:8501
- Backend API docs: http://localhost:8000/docs

## How It Works

```
PDF Upload → Split into chunks → Create embeddings → Store in FAISS
                                                              ↓
User Question → Embed question → Find similar chunks → Send to Claude → Answer
```

## Project Structure

```
RAG chatbot/
├── backend/
│   ├── main.py          # FastAPI server
│   ├── rag.py           # RAG pipeline logic
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── app.py           # Streamlit UI
│   └── requirements.txt
└── README.md
```
