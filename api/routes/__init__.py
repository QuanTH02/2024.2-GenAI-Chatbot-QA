from ..services.chatbot import ChatBot
from ..services.vectorstore_faiss import VectorStore
from ..models import QuestionRequest, UserID, FileDelete
from ..config import USE_GEMINI, GEMINI_MODEL
from fastapi import UploadFile, File, Form, APIRouter
from fastapi.responses import StreamingResponse

bot = ChatBot()
router = APIRouter()
retriever_cache = {}
vectorstore_cache = {}
