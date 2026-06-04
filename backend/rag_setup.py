import os
from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Load globally so it only downloads/loads once!
_embeddings = None
_retriever = None

def get_retriever():
    global _embeddings, _retriever
    
    if _retriever is not None:
        return _retriever
        
    if _embeddings is None:
        print("Loading AI Embeddings model into memory... (This takes a few seconds the first time)")
        _embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    data_path = os.path.join(os.path.dirname(__file__), "data", "best_practices.md")
    if not os.path.exists(data_path):
        return None
        
    loader = TextLoader(data_path)
    docs = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    splits = text_splitter.split_documents(docs)
    
    vectorstore = FAISS.from_documents(splits, _embeddings)
    _retriever = vectorstore.as_retriever()
    return _retriever
