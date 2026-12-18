import streamlit as st

from llm import LLM_MODEL, stream_answer
from pdf_reader import read_pdf
from retrieval import EMBED_MODEL, build_index, search

st.set_page_config(page_title="PDF Q&A (local LLM)", page_icon="📄")
st.title("📄 Ask your PDF")
st.caption(f"Runs fully on your machine with Ollama ({LLM_MODEL} + {EMBED_MODEL})")


@st.cache_resource(show_spinner=False)
def load_document(pdf_bytes: bytes):
    """Read and index a PDF. Cached, so each file is embedded only once."""
    return build_index(read_pdf(pdf_bytes))


with st.sidebar:
    top_k = st.slider("Pages sent to the LLM", 1, 4, 2)
    uploaded = st.file_uploader("Upload a PDF", type="pdf")

if uploaded is None:
    st.info("Upload a PDF in the sidebar to start.")
    st.stop()

try:
    with st.spinner("Reading and indexing the PDF (first time only)..."):
        index = load_document(uploaded.getvalue())
except ValueError as error:
    st.error(str(error))
    st.stop()

st.success(f"Indexed {len(index.pages)} pages from {uploaded.name}")

question = st.text_input("Ask a question about the document")

if question:
    with st.spinner("Searching..."):
        found = search(index, question, top_k)

    st.subheader("Answer")
    st.write_stream(stream_answer(question, found))

    st.subheader("Sources")
    for p in found:
        with st.expander(f"Page {p['page']}"):
            st.write(p["text"])