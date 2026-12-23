import numpy as np
import plotly.express as px
import streamlit as st

LANGS = {".py": "python", ".js": "javascript", ".ts": "typescript", ".java": "java",
         ".c": "c", ".cpp": "cpp", ".go": "go", ".rs": "rust", ".md": "markdown",
         ".yml": "yaml", ".yaml": "yaml", ".json": "json", ".sh": "bash"}


def render(svc, name: str) -> None:
    st.subheader("Document explorer")
    ids = svc.all_ids(name)
    if not ids:
        st.info("This collection is empty.")
        return
    c1, c2 = st.columns([2, 2])
    typed = c2.text_input("…or paste an exact ID")
    picked = c1.selectbox(f"Record (first {len(ids)} IDs)", ids)
    rid = typed.strip() or picked

    data = svc.fetch(name, 1, ids=[rid], embeddings=True)
    if not data["ids"]:
        st.warning(f"No record with ID `{rid}`.")
        return

    doc, meta = data["documents"][0], data["metadatas"][0] or {}
    emb = data.get("embeddings")
    vec = np.asarray(emb[0], dtype=float) if emb is not None and len(emb) else None

    st.markdown(f"**ID** `{rid}`")
    left, right = st.columns([3, 2])
    with left:
        ext = "." + str(meta.get("path", "")).rsplit(".", 1)[-1] if "." in str(meta.get("path", "")) else ""
        st.code(doc or "", language=LANGS.get(ext.lower()), line_numbers=True)
    with right:
        st.markdown("**Metadata**")
        st.json(meta)
        if vec is not None:
            st.markdown("**Embedding**")
            a, b = st.columns(2)
            a.metric("Dimensions", len(vec))
            b.metric("L2 norm", f"{np.linalg.norm(vec):.4f}")
            if not np.any(vec):
                st.warning("This vector is all zeros: a placeholder, not a real embedding.")
        else:
            st.caption("No embedding stored.")

    if vec is not None:
        with st.expander("Embedding values"):
            fig = px.bar(y=vec, labels={"x": "dimension", "y": "value"})
            fig.update_layout(height=220, margin=dict(t=10, b=10))
            st.plotly_chart(fig, use_container_width=True)
            st.code(", ".join(f"{x:.5f}" for x in vec))
