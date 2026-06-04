from typing import TypedDict
from langgraph.graph import StateGraph, END
from backend.agents import get_analyst_agent, get_debugger_agent, get_educator_agent
from backend.rag_setup import get_retriever

# Define the state for our graph
class ReviewState(TypedDict):
    code: str
    context: str
    bug_report: str
    fixed_code: str
    explanation: str

def retrieve_context(state: ReviewState):
    retriever = get_retriever()
    if not retriever:
        return {"context": "No context available."}
    
    # Retrieve documents relevant to the code
    docs = retriever.invoke(state["code"])
    context = "\n".join([doc.page_content for doc in docs])
    return {"context": context}

def analyze_code(state: ReviewState):
    agent = get_analyst_agent()
    report = agent.invoke({"context": state["context"], "code": state["code"]})
    return {"bug_report": report}

def debug_code(state: ReviewState):
    agent = get_debugger_agent()
    fixed = agent.invoke({"code": state["code"], "bug_report": state["bug_report"]})
    return {"fixed_code": fixed}

def explain_fixes(state: ReviewState):
    agent = get_educator_agent()
    explanation = agent.invoke({
        "code": state["code"], 
        "bug_report": state["bug_report"], 
        "fixed_code": state["fixed_code"]
    })
    return {"explanation": explanation}

def build_graph():
    workflow = StateGraph(ReviewState)
    
    workflow.add_node("retrieve", retrieve_context)
    workflow.add_node("analyze", analyze_code)
    workflow.add_node("debug", debug_code)
    workflow.add_node("explain", explain_fixes)
    
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "analyze")
    workflow.add_edge("analyze", "debug")
    workflow.add_edge("debug", "explain")
    workflow.add_edge("explain", END)
    
    return workflow.compile()
