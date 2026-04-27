import streamlit as st
import os
import time
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_community.document_loaders import WebBaseLoader
from langchain.embeddings import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate

# ✅ REQUIRED imports (your missing part)
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain

# --------------------------------------------------
# ENV SETUP
# --------------------------------------------------
load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    st.error("GROQ_API_KEY not found in environment variables")
    st.stop()

# --------------------------------------------------
# VECTOR STORE SETUP (cached in session)
# --------------------------------------------------
if "vectors" not in st.session_state:
    embeddings = OllamaEmbeddings(model="nomic-embed-text")


    loader = WebBaseLoader("https://docs.smith.langchain.com/")
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    final_docs = splitter.split_documents(docs[:5])

    vectors = FAISS.from_documents(final_docs, embeddings)

    st.session_state.vectors = vectors

# --------------------------------------------------
# UI
# --------------------------------------------------
st.title("🔎 ChatGroq RAG Demo")

llm = ChatGroq(
    groq_api_key=groq_api_key,
    model_name="qwen/qwen3-32b"
)

prompt_template = ChatPromptTemplate.from_template(
    """
Answer the question using ONLY the provided context.
Be precise and factual.

<context>
{context}
</context>

Question:
{input}
"""
)

# --------------------------------------------------
# RAG CHAINS
# --------------------------------------------------
document_chain = create_stuff_documents_chain(llm, prompt_template)

retriever = st.session_state.vectors.as_retriever(
    search_kwargs={"k": 4}
)

retrieval_chain = create_retrieval_chain(
    retriever,
    document_chain
)

# --------------------------------------------------
# QUERY
# --------------------------------------------------
user_prompt = st.text_input("Ask something about LangSmith docs")

if user_prompt:
    start = time.process_time()
    response = retrieval_chain.invoke({"input": user_prompt})
    elapsed = time.process_time() - start

    st.write(response["answer"])
    st.caption(f"⏱️ Response time: {elapsed:.2f}s")

    with st.expander("📄 Retrieved Chunks"):
        for i, doc in enumerate(response["context"], 1):
            st.markdown(f"**Chunk {i}:**")
            st.write(doc.page_content)
            st.write("---")
