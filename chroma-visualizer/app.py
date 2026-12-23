import streamlit as st

from components import collections, documents, embeddings, overview, search
from services.chroma_service import ChromaService

st.set_page_config(page_title="Chroma Visualizer", page_icon="🔭", layout="wide")
st.markdown("""
<style>
  .block-container {padding-top: 2rem; max-width: 1300px;}
  div[data-testid="stMetric"] {background: rgba(128,128,128,.08); border-radius: 12px; padding: 14px 18px;}
</style>
""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="Connecting to ChromaDB…")
def get_service() -> ChromaService:
    return ChromaService()


try:
    svc = get_service()
    cols = svc.collections()
except Exception as e:  # connection problems are shown, not crashed
    st.title("🔭 Chroma Visualizer")
    st.error(f"Cannot reach ChromaDB: {e}")
    st.caption("Check CHROMA_HOST / CHROMA_PORT or the mounted CHROMA_PATH, then reload.")
    st.stop()

with st.sidebar:
    st.title("🔭 Chroma Visualizer")
    st.caption("Read-only explorer")
    st.write(f"**Source**  \n{svc.describe()}")
    if st.button("↻ Reload data", use_container_width=True):
        svc.refresh()
        st.cache_data.clear()
        st.rerun()
    names = [c["name"] for c in cols]
    selected = st.selectbox("Collection", names) if names else None
    st.divider()
    st.caption("🔒 No write, delete, reset or re-embed operation exists in this app.")

tab_over, tab_col, tab_doc, tab_search, tab_emb = st.tabs(
    ["Overview", "Collection", "Document", "Semantic search", "Embeddings map"])

with tab_over:
    overview.render(svc, cols)
if selected is None:
    for t in (tab_col, tab_doc, tab_search, tab_emb):
        with t:
            st.info("No collection to explore yet.")
else:
    with tab_col:
        collections.render(svc, selected)
    with tab_doc:
        documents.render(svc, selected)
    with tab_search:
        search.render(svc, selected)
    with tab_emb:
        embeddings.render(svc, selected)
