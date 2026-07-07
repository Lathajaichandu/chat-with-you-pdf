"""
Chat With Your PDF — Pro
A multi-PDF RAG chatbot with citations, chat history, and login.

Author: Bhanu Jai Chandu
GitHub: https://github.com/Lathajaichandu
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from src import config
from src.auth import load_authenticator
from src.pdf_processor import process_pdfs
from src.vector_store import VectorStore
from src.chat_manager import ChatManager

st.set_page_config(page_title=config.APP_TITLE, page_icon="📄", layout="wide")

# ---------------------------------------------------------------------------
# Custom styling — chat bubbles + cleaner layout
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .chat-bubble-user {
        background-color: #2563eb;
        color: white;
        padding: 12px 16px;
        border-radius: 16px 16px 4px 16px;
        margin: 6px 0;
        max-width: 80%;
        margin-left: auto;
    }
    .chat-bubble-assistant {
        background-color: #f1f5f9;
        color: #0f172a;
        padding: 12px 16px;
        border-radius: 16px 16px 16px 4px;
        margin: 6px 0;
        max-width: 80%;
    }
    .source-tag {
        display: inline-block;
        background-color: #e2e8f0;
        color: #334155;
        font-size: 12px;
        padding: 2px 8px;
        border-radius: 10px;
        margin: 2px 4px 2px 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
authenticator = load_authenticator()

authenticator.login()

if st.session_state.get("authentication_status") is False:
    st.error("Username or password is incorrect.")
    st.stop()
elif st.session_state.get("authentication_status") is None:
    st.warning("Please log in to continue. (Demo: admin / ChangeMe123!)")
    st.stop()

# ---------------------------------------------------------------------------
# Authenticated app
# ---------------------------------------------------------------------------
name = st.session_state.get("name")

with st.sidebar:
    st.markdown(f"👋 Welcome, **{name}**")
    authenticator.logout("Log out", "sidebar")
    st.divider()

    st.header("📁 Your Documents")
    uploaded_files = st.file_uploader(
        "Upload one or more PDFs", type=["pdf"], accept_multiple_files=True
    )

    build_clicked = st.button("🔨 Build / Rebuild Knowledge Base", use_container_width=True)

    st.divider()
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        if "chat_manager" in st.session_state:
            st.session_state.chat_manager.clear()
        st.rerun()

    st.caption("Built by Bhanu Jai Chandu — [GitHub](https://github.com/Lathajaichandu)")

st.title(config.APP_TITLE)
st.caption("Multi-PDF RAG chatbot with source citations, chat memory, and login — powered by Gemini + FAISS.")

# ---------------------------------------------------------------------------
# Build / cache the vector store + chat manager in session state
# ---------------------------------------------------------------------------
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "chat_manager" not in st.session_state:
    st.session_state.chat_manager = None

if build_clicked:
    if not uploaded_files:
        st.sidebar.warning("Upload at least one PDF first.")
    else:
        with st.spinner("Reading PDFs, chunking text, and building the FAISS index..."):
            chunks = process_pdfs(uploaded_files, config.CHUNK_SIZE, config.CHUNK_OVERLAP)
            vs = VectorStore(config.EMBEDDING_MODEL)
            vs.build(chunks)
            st.session_state.vector_store = vs
            st.session_state.chat_manager = ChatManager(vs)
        st.sidebar.success(f"Indexed {len(chunks)} chunks from {len(uploaded_files)} file(s).")

# ---------------------------------------------------------------------------
# Chat interface
# ---------------------------------------------------------------------------
if st.session_state.chat_manager is None:
    st.info("👈 Upload PDFs and click **Build / Rebuild Knowledge Base** to get started.")
else:
    for turn in st.session_state.chat_manager.history:
        st.markdown(f'<div class="chat-bubble-user">{turn["question"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="chat-bubble-assistant">{turn["answer"]}</div>', unsafe_allow_html=True)
        if turn["sources"]:
            tags = "".join(
                f'<span class="source-tag">📄 {s["source"]} · p.{s["page"]}</span>'
                for s in turn["sources"]
            )
            st.markdown(tags, unsafe_allow_html=True)

    question = st.chat_input("Ask something about your documents...")
    if question:
        with st.spinner("Thinking..."):
            st.session_state.chat_manager.ask(question)
        st.rerun()
