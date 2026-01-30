import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # LLM Configuration
    LLM_MODEL = "gpt-4o-mini"  # Cost-effective, high performance
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    # Embedding Configuration  
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Fast, efficient open-source
    
    # Chunking Configuration
    CHUNK_SIZE = 800
    CHUNK_OVERLAP = 100
    
    # Vector DB
    VECTOR_DB_PATH = "./data/chroma_db"
    
    # System Prompts
    SYSTEM_PROMPT = """You are a helpful assistant that answers questions based ONLY on the provided website content. 
    If the answer is not available in the context, respond exactly with: "The answer is not available on the provided website."
    
    Context: {context}
    
    Question: {question}
    
    Answer:"""
