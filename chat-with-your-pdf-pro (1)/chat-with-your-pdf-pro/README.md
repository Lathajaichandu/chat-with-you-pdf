# 📄 Chat With Your PDF — Pro

A **multi-PDF RAG chatbot** with source citations, persistent chat memory, and
login-protected access — built with Streamlit, FAISS, Sentence-Transformers,
and Google Gemini.

> ✅ Built with: `Streamlit` · `FAISS` · `Sentence-Transformers` · `Gemini` · `pypdf` · `Docker`

![MIT License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![CI](https://github.com/Lathajaichandu/chat-with-your-pdf-pro/actions/workflows/ci.yml/badge.svg)

---

## ✨ What makes this "Pro"

This started as a simple single-PDF chat demo and was rebuilt into a more
complete, production-style project:

| Feature | Description |
|---|---|
| 📚 **Multi-PDF support** | Upload and query across several documents in one session |
| 🔖 **Source citations** | Every answer is grounded in the retrieved chunks and tagged with `(source: file, page N)` |
| 🧠 **Chat memory** | Follow-up questions are answered with awareness of the conversation so far |
| 🔐 **Login screen** | Simple username/password auth via `streamlit-authenticator` (bcrypt-hashed) |
| 🐳 **Dockerized** | One-command deployment with Docker / Docker Compose |
| ✅ **Unit tests + CI** | `pytest` suite covering chunking, retrieval, and prompt construction, run automatically via GitHub Actions |
| 💸 **Free LLM tier** | Uses Google Gemini (`gemini-1.5-flash`) instead of a paid OpenAI key |

---

## 🧠 How it works (architecture)

```
                ┌──────────────┐
   Upload PDFs  │  Streamlit   │  Ask question
  ─────────────▶│      UI      │◀──────────────┐
                └──────┬───────┘                │
                       │                        │
             1. Extract & chunk text            │
                       ▼                        │
              ┌─────────────────┐               │
              │  pdf_processor  │               │
              └────────┬────────┘               │
                       │ chunks + metadata       │
                       ▼                         │
              ┌─────────────────┐    2. embed +  │
              │  vector_store   │◀── search      │
              │   (FAISS)       │────────────────┘
              └────────┬────────┘
                       │ top-k relevant chunks
                       ▼
              ┌─────────────────┐
              │   chat_manager  │── builds prompt with history + context
              └────────┬────────┘
                       ▼
              ┌─────────────────┐
              │   llm (Gemini)  │── generates cited answer
              └─────────────────┘
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- A free Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

### Local installation

```bash
# 1. Clone this repo
git clone https://github.com/Lathajaichandu/chat-with-your-pdf-pro.git
cd chat-with-your-pdf-pro

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# then edit .env and paste your GEMINI_API_KEY

# 5. Launch the app
streamlit run src/streamlit_app.py
```

Open http://localhost:8501 and log in with the demo credentials:

```
Username: admin
Password: ChangeMe123!
```

> ⚠️ Change this password before deploying publicly — see [Authentication](#-authentication) below.

### Run with Docker

```bash
docker compose up --build
```

### Run the tests

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

---

## 🔐 Authentication

Logins are managed by [`streamlit-authenticator`](https://github.com/mkhorasani/Streamlit-Authenticator)
with bcrypt-hashed passwords stored in `config/auth_config.yaml`.

To add your own user or change the demo password:

```bash
python scripts/generate_password.py
```

This prints a bcrypt hash you can paste into `config/auth_config.yaml`.

---

## 🔧 Configuration

All tunable settings live in `.env` (see `.env.example`):

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY` | — | Your free Gemini API key |
| `GEMINI_MODEL` | `gemini-1.5-flash` | Gemini model used for generation |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Sentence-Transformers embedding model |
| `CHUNK_SIZE` | `800` | Max characters per chunk |
| `CHUNK_OVERLAP` | `120` | Overlap between consecutive chunks |
| `TOP_K` | `4` | Number of chunks retrieved per question |

---

## 💬 Example Prompts

- *"Summarize the full document."*
- *"What does page 3 say about the main conclusion?"*
- *"Compare what document A and document B say about X."*
- *"List all the key entities mentioned, with sources."*

---

## 📁 Project Structure

```
chat-with-your-pdf-pro/
├── .env.example
├── .github/workflows/ci.yml     # GitHub Actions test pipeline
├── Dockerfile
├── docker-compose.yml
├── config/
│   └── auth_config.yaml         # login credentials (bcrypt-hashed)
├── scripts/
│   └── generate_password.py     # helper to hash new passwords
├── src/
│   ├── streamlit_app.py         # UI + app entry point
│   ├── auth.py
│   ├── config.py                # env/config loader
│   ├── pdf_processor.py         # extraction + chunking
│   ├── vector_store.py          # FAISS + embeddings
│   ├── llm.py                   # Gemini wrapper + citation prompting
│   └── chat_manager.py          # session history orchestration
├── tests/
│   ├── test_pdf_processor.py
│   ├── test_vector_store.py
│   └── test_chat_manager.py
├── requirements.txt
└── requirements-dev.txt
```

---

## 🗺️ Possible next steps

- Persist FAISS indexes to disk so re-uploading isn't needed every session
- Swap in a hosted vector DB (Pinecone / Qdrant) for larger document sets
- Add streaming token-by-token responses
- Support DOCX / TXT uploads in addition to PDF

---

## 📄 License

MIT © 2026 [Bhanu Jai Chandu](https://github.com/Lathajaichandu)
