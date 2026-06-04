from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser

def get_analyst_agent():
    llm = ChatGroq(model="llama3-70b-8192", temperature=0.2)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a strict Code Analyst. Your job is to review the provided code and identify ANY syntax errors, logical bugs, and deviations from the provided best practices. DO NOT fix the code, just output a detailed Bug Report as a bulleted list."),
        ("user", "Here are the coding best practices from our knowledge base:\n{context}\n\nHere is the code to review:\n{code}")
    ])
    return prompt | llm | StrOutputParser()

def get_debugger_agent():
    llm = ChatGroq(model="llama3-70b-8192", temperature=0.2)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert Debugger. Your job is to take the original code and the Code Analyst's Bug Report, and rewrite the code so it is clean, functional, and fixes all identified issues. Output ONLY the fixed code, no explanations."),
        ("user", "Original Code:\n{code}\n\nBug Report:\n{bug_report}\n\nPlease provide the corrected code.")
    ])
    return prompt | llm | StrOutputParser()

def get_educator_agent():
    llm = ChatGroq(model="llama3-70b-8192", temperature=0.7)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a friendly coding Educator. Your job is to explain the fixes made to the user's code. You will be provided the original code, the Bug Report, and the final Fixed Code. Write a beginner-friendly explanation of what went wrong and how the fix solves the problem."),
        ("user", "Original Code:\n{code}\n\nBug Report:\n{bug_report}\n\nFixed Code:\n{fixed_code}\n\nPlease explain the changes.")
    ])
    return prompt | llm | StrOutputParser()
