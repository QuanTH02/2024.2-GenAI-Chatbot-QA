from ..config import *
from langchain_openai import ChatOpenAI
from langchain_openai import OpenAIEmbeddings
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.document_compressors.flashrank_rerank import FlashrankRerank
from flashrank import Ranker
from langchain.retrievers import ContextualCompressionRetriever
from pydantic import BaseModel
from dotenv import load_dotenv, find_dotenv
from langchain.callbacks import AsyncIteratorCallbackHandler

import asyncio
from typing import AsyncIterable

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from langchain_community.vectorstores import FAISS
import os
from fastapi import UploadFile, File, Form
import shutil
from ..database.database import SQLDatabase


load_dotenv(find_dotenv())

# Initialize embedding model (free or OpenAI)
try:
    if USE_FREE_EMBEDDINGS:
        print(f"🆓 Using free embedding model: {FREE_EMBEDDING_MODEL}")
        from langchain_huggingface import HuggingFaceEmbeddings
        model_embedding = HuggingFaceEmbeddings(
            model_name=FREE_EMBEDDING_MODEL,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
    else:
        print(f"🔑 Using OpenAI embedding model: {MODEL_EMBEDDING}")
        model_embedding = OpenAIEmbeddings(model=MODEL_EMBEDDING)
except Exception as e:
    print(f"⚠️ Error initializing embedding model: {e}")
    print("🔄 Falling back to free embedding model...")
    from langchain_huggingface import HuggingFaceEmbeddings
    model_embedding = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )

sql_conn = SQLDatabase()



