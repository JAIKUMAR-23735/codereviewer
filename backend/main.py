from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os
import re

load_dotenv()

app = FastAPI(title="Code Reviewer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the HuggingFace model ONCE at server startup
print("[STARTUP] Loading HuggingFace embedding model... (one-time setup, please wait)")
_embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

data_path = os.path.join(os.path.dirname(__file__), "data", "best_practices.md")
loader = TextLoader(data_path, encoding="utf-8")
docs = loader.load()
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
splits = splitter.split_documents(docs)
_vectorstore = FAISS.from_documents(splits, _embeddings)
_retriever = _vectorstore.as_retriever()
print("[READY] Embedding model loaded! Server is ready.")

class ReviewRequest(BaseModel):
    code: str

class ReviewResponse(BaseModel):
    bug_report: str
    fixed_code: str
    explanation: str
    quality_score: int
    quality_breakdown: str

@app.post("/api/review", response_model=ReviewResponse)
async def review_code(request: ReviewRequest):
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY not found in .env file")

    try:
        # RAG: Retrieve relevant context
        retrieved_docs = _retriever.invoke(request.code)
        context = "\n".join([d.page_content for d in retrieved_docs])

        llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.2, groq_api_key=groq_api_key)

        # Agent 1: Code Analyst
        analyst_chain = ChatPromptTemplate.from_messages([
            ("system", "You are a strict Code Analyst. Review the provided code and identify syntax errors, logical bugs, and bad practices based on the best practices below. DO NOT fix anything - just output a bullet-point Bug Report."),
            ("user", "Best Practices:\n{context}\n\nCode to Review:\n```\n{code}\n```")
        ]) | llm | StrOutputParser()
        bug_report = analyst_chain.invoke({"context": context, "code": request.code})

        # Agent 2: Debugger
        debugger_chain = ChatPromptTemplate.from_messages([
            ("system", "You are an expert Debugger. Fix the code based on the bug report. Output ONLY the corrected code inside a code block. No extra text."),
            ("user", "Original Code:\n```\n{code}\n```\n\nBug Report:\n{bug_report}")
        ]) | llm | StrOutputParser()
        fixed_code = debugger_chain.invoke({"code": request.code, "bug_report": bug_report})

        # Agent 3: Educator
        educator_llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7, groq_api_key=groq_api_key)
        educator_chain = ChatPromptTemplate.from_messages([
            ("system", "You are a friendly coding Educator. Explain to a beginner what was wrong with the original code and how the fixed version solves the problem. Be simple and encouraging."),
            ("user", "Original Code:\n```\n{code}\n```\n\nBug Report:\n{bug_report}\n\nFixed Code:\n{fixed_code}")
        ]) | educator_llm | StrOutputParser()
        explanation = educator_chain.invoke({
            "code": request.code,
            "bug_report": bug_report,
            "fixed_code": fixed_code
        })

        # Agent 4: Quality Scorer
        scorer_chain = ChatPromptTemplate.from_messages([
            ("system", """You are a Code Quality Scorer. Analyze the code and give it an overall quality score out of 100.
Score it across 5 dimensions (each out of 20):
1. Correctness (does it work / have bugs)
2. Readability (naming, formatting, clarity)
3. Best Practices (follows conventions)
4. Error Handling (handles edge cases)
5. Efficiency (performance, no waste)

You MUST respond in EXACTLY this format and nothing else:
SCORE: <number>
CORRECTNESS: <score>/20 - <one line reason>
READABILITY: <score>/20 - <one line reason>
BEST_PRACTICES: <score>/20 - <one line reason>
ERROR_HANDLING: <score>/20 - <one line reason>
EFFICIENCY: <score>/20 - <one line reason>"""),
            ("user", "Code to score:\n```\n{code}\n```\n\nBug Report for reference:\n{bug_report}")
        ]) | llm | StrOutputParser()
        quality_raw = scorer_chain.invoke({"code": request.code, "bug_report": bug_report})

        # Parse score from the response
        score_match = re.search(r'SCORE:\s*(\d+)', quality_raw)
        quality_score = int(score_match.group(1)) if score_match else 50
        quality_score = max(0, min(100, quality_score))

        # Clean code block
        clean_fixed = fixed_code.strip()
        if clean_fixed.startswith("```"):
            lines = clean_fixed.split("\n")
            clean_fixed = "\n".join(lines[1:])
            if clean_fixed.endswith("```"):
                clean_fixed = clean_fixed[:-3].strip()

        return ReviewResponse(
            bug_report=bug_report,
            fixed_code=clean_fixed,
            explanation=explanation,
            quality_score=quality_score,
            quality_breakdown=quality_raw
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent Error: {str(e)}")


# ============================================================
# Educator Chatbot Endpoint
# ============================================================
class ChatMessage(BaseModel):
    role: str   # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = []
    code_context: str = ""
    bug_report_context: str = ""
    fixed_code_context: str = ""

class ChatResponse(BaseModel):
    reply: str

@app.post("/api/chat", response_model=ChatResponse)
async def chat_with_educator(request: ChatRequest):
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY not found in .env file")

    try:
        from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

        llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7, groq_api_key=groq_api_key)

        system_prompt = """You are a friendly, interactive coding Educator chatbot. 
You have already reviewed the user's code and generated a bug report and fixed version.
Now the user wants to ask follow-up questions about their code, the bugs, or programming concepts in general.

Be encouraging, clear, and beginner-friendly. Use examples when helpful.
Keep responses concise and focused (2-4 paragraphs max).

Here is the context from the code review:
--- ORIGINAL CODE ---
{code}

--- BUG REPORT ---
{bug_report}

--- FIXED CODE ---
{fixed_code}
---""".format(
            code=request.code_context or "No code provided.",
            bug_report=request.bug_report_context or "No bug report.",
            fixed_code=request.fixed_code_context or "No fixed code."
        )

        # Build message history
        messages = [SystemMessage(content=system_prompt)]
        for msg in request.history[-10:]:  # Keep last 10 messages for context
            if msg.role == "user":
                messages.append(HumanMessage(content=msg.content))
            else:
                messages.append(AIMessage(content=msg.content))

        # Add current message
        messages.append(HumanMessage(content=request.message))

        response = llm.invoke(messages)
        return ChatResponse(reply=response.content)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat Error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
