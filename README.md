# 🤖 AI Code Reviewer — Multi-Agent System

A powerful **multi-agent AI web application** that analyzes, scores, fixes, and explains your code using **LangChain**, **LangGraph**, **RAG (FAISS)**, and **Groq Llama 3.3**. It also features an **interactive Educator chatbot** for follow-up questions.

![AI Code Reviewer Banner](https://img.shields.io/badge/AI-Multi--Agent-blue?style=for-the-badge&logo=openai)
![LangChain](https://img.shields.io/badge/LangChain-Powered-green?style=for-the-badge)
![Groq](https://img.shields.io/badge/Groq-Llama%203.3-orange?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-teal?style=for-the-badge)

---

## ✨ Features

| Agent | Role |
|-------|------|
| 🔍 **Code Analyst** | Scans for syntax errors, bugs, and bad practices |
| ⭐ **Quality Scorer** | Rates your code out of 100 across 5 dimensions |
| 🔧 **Debugger** | Rewrites and fixes the code cleanly |
| 📚 **Educator** | Explains what went wrong and how the fix works |
| 💬 **Educator Chatbot** | Interactive follow-up Q&A about your code |

### Quality Score Dimensions
- ✅ Correctness (20 pts)
- 📖 Readability (20 pts)
- 📏 Best Practices (20 pts)
- 🛡️ Error Handling (20 pts)
- ⚡ Efficiency (20 pts)

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | HTML, Vanilla CSS, JavaScript |
| **Backend** | FastAPI (Python) |
| **AI Agents** | LangChain + Groq Llama 3.3 70B |
| **RAG** | FAISS Vector Store + HuggingFace MiniLM Embeddings |
| **LLM Provider** | [Groq](https://console.groq.com/) (free tier available) |

---

## 📁 Project Structure

```
code_reviewer_webapp/
│
├── backend/
│   ├── main.py            # FastAPI server + all 4 agents + chatbot endpoint
│   ├── agents.py          # Agent definitions (legacy)
│   ├── graph.py           # LangGraph workflow (legacy)
│   ├── rag_setup.py       # RAG vector store setup (legacy)
│   ├── requirements.txt   # Python dependencies
│   └── data/
│       └── best_practices.md   # RAG Knowledge Base
│
├── frontend/
│   ├── index.html         # Web UI
│   ├── style.css          # Premium dark mode styling
│   └── main.js            # Frontend logic + chatbot
│
├── .env                   # API Keys (NOT committed to git)
└── README.md              # This file
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- A free [Groq API Key](https://console.groq.com/)

### 1. Clone the Repository
```bash
git clone https://github.com/JAIKUMAR-23735/codereviewer.git
cd codereviewer
```

### 2. Install Python Dependencies
```bash
pip install -r backend/requirements.txt
```

### 3. Set Up Your API Key
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_groq_api_key_here
```
> Get your free key at: https://console.groq.com/

### 4. Start the Backend Server
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --app-dir .
```
Wait until you see:
```
Application startup complete.
Uvicorn running on http://0.0.0.0:8000
```

### 5. Open the Web App
Open `frontend/index.html` in your browser.

---

## 🧠 How RAG Works

The app uses **Retrieval-Augmented Generation (RAG)** to ground the AI agents in real coding best practices:

1. **Knowledge Base** — `backend/data/best_practices.md` contains coding rules
2. **Embeddings** — HuggingFace `all-MiniLM-L6-v2` converts the rules to vectors
3. **FAISS Vector Store** — Stores and searches the vectors at startup
4. **Retrieval** — When you submit code, the most relevant rules are fetched
5. **Augmented Prompt** — The rules are injected into the Code Analyst's prompt

> 💡 **Tip:** Add more rules to `best_practices.md` to expand the knowledge base!

---

## 💬 How the Chatbot Works

After every code review, the **Educator Chatbot** is automatically loaded with:
- Your original code
- The Bug Report
- The Fixed Code

You can then ask follow-up questions like:
- *"Why is a bare except dangerous?"*
- *"Can you explain the fixed code line by line?"*
- *"What is the difference between except and except Exception?"*

The chatbot remembers the last 10 messages of your conversation.

---

## 🔑 Environment Variables

| Variable | Description |
|----------|-------------|
| `GROQ_API_KEY` | Your Groq API key (required) |

---

## 📸 App Preview

> Dark mode, glassmorphic design with animated background orbs, real-time agent progress indicators, quality score ring chart, and interactive chatbot.

---

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m 'Add my feature'`
4. Push to the branch: `git push origin feature/my-feature`
5. Open a Pull Request

---

## 📄 License

MIT License — feel free to use, modify, and distribute.

---

## 👨‍💻 Author

**JAIKUMAR** — [GitHub](https://github.com/JAIKUMAR-23735)
