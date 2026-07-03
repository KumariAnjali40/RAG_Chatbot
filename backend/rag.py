from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader
import os
import urllib.request
import json


class RAGPipeline:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        self.vectorstore = None
        self.uploaded_docs = []

        self.use_ollama = not os.getenv("ANTHROPIC_API_KEY")
        if not self.use_ollama:
            import anthropic
            self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def load_document(self, file_path: str, filename: str):
        loader = PyPDFLoader(file_path)
        documents = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = splitter.split_documents(documents)

        if self.vectorstore is None:
            self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        else:
            new_store = FAISS.from_documents(chunks, self.embeddings)
            self.vectorstore.merge_from(new_store)

        self.uploaded_docs.append(filename)
        return len(chunks)

    def _ask_ollama(self, context: str, question: str) -> str:
        prompt = f"""Answer the question based only on the context below.
If the answer is not in the context, say "I couldn't find this information in the uploaded documents."

Context:
{context}

Question: {question}"""

        payload = json.dumps({
            "model": "llama3.2",
            "prompt": prompt,
            "stream": False
        }).encode("utf-8")

        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result["response"]

    def _ask_claude(self, context: str, question: str) -> str:
        message = self.client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            system="You are a helpful assistant that answers questions based on provided document context. Always be accurate and cite information from the context.",
            messages=[
                {
                    "role": "user",
                    "content": f"""Answer the question based only on the context below.
If the answer is not in the context, say "I couldn't find this information in the uploaded documents."

Context:
{context}

Question: {question}"""
                }
            ]
        )
        return message.content[0].text

    def query(self, question: str, k: int = 4):
        if not self.vectorstore:
            return {"answer": "Please upload a document first.", "sources": []}

        docs = self.vectorstore.similarity_search(question, k=k)
        context = "\n\n".join([doc.page_content for doc in docs])

        if self.use_ollama:
            answer = self._ask_ollama(context, question)
        else:
            answer = self._ask_claude(context, question)

        return {
            "answer": answer,
            "sources": [
                {
                    "content": doc.page_content[:300],
                    "page": doc.metadata.get("page", 0) + 1
                }
                for doc in docs
            ]
        }

    def get_documents(self):
        return self.uploaded_docs

    def clear(self):
        self.vectorstore = None
        self.uploaded_docs = []
