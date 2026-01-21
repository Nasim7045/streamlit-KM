import streamlit as st
import requests
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import time

# =========================================================
# CONFIG  (DEV ONLY – DO NOT PUSH TO PUBLIC REPO)
# =========================================================

OPENROUTER_API_KEY = "1LLLL" # <-- PUT YOUR KEY HERE
MODEL = "mistralai/mistral-7b-instruct"

HEADERS = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost",
    "X-Title": "PDF-QA-Streamlit"
}

# =========================================================
# FUNCTIONS
# =========================================================

def read_pdf(pdf):
    reader = PdfReader(pdf)
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text:
            pages.append({
                "page": i + 1,
                "content": text
            })
    return pages


def split_text(pages):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,  # reduced chunk size for faster LLM responses
        chunk_overlap=150
    )

    texts = []
    metadatas = []

    for page in pages:
        chunks = splitter.split_text(page["content"])
        for chunk in chunks:
            texts.append(chunk)
            metadatas.append({
                "page": page["page"],
                "preview": chunk[:200]
            })

    return texts, metadatas


def build_vectorstore(texts, metadatas):
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    return FAISS.from_texts(texts, embeddings, metadatas=metadatas)


def query_llm(context, question, retries=3):
    prompt = f"""
You are an AI assistant.

RULES:
- Answer ONLY from the given PDF context
- If answer is not present, say: "Not found in the document"
- Do NOT use outside knowledge

PDF CONTEXT:
{context}

QUESTION:
{question}

FORMAT:
1. Answer
2. Short explanation
"""

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    for attempt in range(retries):
        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=HEADERS,
                json=payload,
                timeout=180  # increased timeout
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
        except requests.exceptions.ReadTimeout:
            if attempt < retries - 1:
                time.sleep(2)
                continue
            else:
                return "❌ Request timed out. Please try again."
        except requests.exceptions.RequestException as e:
            return f"❌ Request failed: {str(e)}"

# =========================================================
# STREAMLIT UI
# =========================================================

st.set_page_config(page_title="PDF Question Answering", layout="wide")
st.title("📄 PDF Question Answering (With Sources)")

if not OPENROUTER_API_KEY.startswith("sk-or-"):
    st.error("Invalid OpenRouter API key")
    st.stop()

uploaded_pdf = st.file_uploader("Upload your PDF", type=["pdf"])

if uploaded_pdf:
    with st.spinner("Reading PDF..."):
        pages = read_pdf(uploaded_pdf)

    if not pages:
        st.error("No readable text found in PDF")
        st.stop()

    with st.spinner("Processing document..."):
        texts, metadatas = split_text(pages)
        vectorstore = build_vectorstore(texts, metadatas)

    st.success("PDF processed successfully")

    question = st.text_input("Ask a question based on the PDF")

    if question:
        with st.spinner("Searching document and generating answer..."):
            # Reduced k for faster response
            docs = vectorstore.similarity_search(question, k=2)
            context = "\n\n".join([d.page_content[:1000] for d in docs])  # limit context

            answer = query_llm(context, question)

        st.subheader("✅ Answer")
        st.write(answer)

        st.subheader("📚 Sources used (from PDF)")
        for i, doc in enumerate(docs, 1):
            st.markdown(f"**Source {i} — Page {doc.metadata['page']}**")
            st.write(doc.page_content[:1000])  # limit displayed text for readability

















import streamlit as st
import requests
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

# =========================================================
# CONFIG  (DEV ONLY – DO NOT PUSH TO PUBLIC REPO)
# =========================================================

OPENROUTER_API_KEY = "????????????????????"  # <-- PUT YOUR KEY HERE
MODEL = "mistralai/mistral-7b-instruct"

HEADERS = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost",
    "X-Title": "PDF-QA-Streamlit"
}

# =========================================================
# FUNCTIONS
# =========================================================

def read_pdf(pdf):
    reader = PdfReader(pdf)
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text:
            pages.append({
                "page": i + 1,
                "content": text
            })
    return pages


def split_text(pages):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=200
    )

    texts = []
    metadatas = []

    for page in pages:
        chunks = splitter.split_text(page["content"])
        for chunk in chunks:
            texts.append(chunk)
            metadatas.append({
                "page": page["page"],
                "preview": chunk[:200]
            })

    return texts, metadatas


def build_vectorstore(texts, metadatas):
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    return FAISS.from_texts(texts, embeddings, metadatas=metadatas)


def query_llm(context, question):
    prompt = f"""
You are an AI assistant.

RULES:
- Answer ONLY from the given PDF context
- If answer is not present, say: "Not found in the document"
- Do NOT use outside knowledge

PDF CONTEXT:
{context}

QUESTION:
{question}

FORMAT:
1. Answer
2. Short explanation
"""

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers=HEADERS,
        json=payload,
        timeout=60
    )

    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


# =========================================================
# STREAMLIT UI
# =========================================================

st.set_page_config(page_title="PDF Question Answering", layout="wide")
st.title("📄 PDF Question Answering (With Sources)")

if not OPENROUTER_API_KEY.startswith("sk-or-"):
    st.error("Invalid OpenRouter API key")
    st.stop()

uploaded_pdf = st.file_uploader("Upload your PDF", type=["pdf"])

if uploaded_pdf:
    with st.spinner("Reading PDF..."):
        pages = read_pdf(uploaded_pdf)

    if not pages:
        st.error("No readable text found in PDF")
        st.stop()

    with st.spinner("Processing document..."):
        texts, metadatas = split_text(pages)
        vectorstore = build_vectorstore(texts, metadatas)

    st.success("PDF processed successfully")

    question = st.text_input("Ask a question based on the PDF")

    if question:
        with st.spinner("Searching document and generating answer..."):
            docs = vectorstore.similarity_search(question, k=3)

            context = "\n\n".join([d.page_content for d in docs])
            answer = query_llm(context, question)

        st.subheader("✅ Answer")
        st.write(answer)

        st.subheader("📚 Sources used (from PDF)")
        for i, doc in enumerate(docs, 1):
            st.markdown(f"**Source {i} — Page {doc.metadata['page']}**")
            st.write(doc.page_content)

