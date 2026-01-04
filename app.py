from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
import os

from langchain_groq import ChatGroq
from langchain.memory import ConversationBufferMemory
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

load_dotenv()

app = FastAPI(title="LangChain Groq Chatbot API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# LLM
llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="openai/gpt-oss-20b"
)

memory = ConversationBufferMemory(return_messages=True)

class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str

# ✅ API ROUTE
@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    response = llm.invoke(request.question)
    answer = response.content if hasattr(response, "content") else str(response)

    memory.chat_memory.add_user_message(request.question)
    memory.chat_memory.add_ai_message(answer)

    return {"answer": answer}

@app.get("/api/health")
def health():
    return {"status": "OK"}

# ✅ FRONTEND (NOT ROOT)
frontend_path = os.path.join(os.path.dirname(__file__), "frontend")
app.mount("/frontend", StaticFiles(directory=frontend_path, html=True), name="frontend")
