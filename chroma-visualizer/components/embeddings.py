import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


def _project(X: np.ndarray, method: str) -> np.ndarray:
    from sklearn.decomposition import PCA
    from sklearn.manifold import TSNE
    if method == "PCA":
        return PCA(n_components=2).fit_transform(X)
    perplexity = max(2, min(30, (len(X) - 1) // 3))
    return TSNE(n_components=2, perplexity=perplexity, init="pca",
                random_state=42).fit_transform(X)


@st.cache_data(show_spinner="Projecting embeddings…")
def _compute(ids, matrix_bytes, shape, method):
    X = np.frombuffer(matrix_bytes, dtype=float).reshape(shape)
    return _project(X, method)


def render(svc, name: str) -> None:
    st.subheader("Embeddings map")
    c1, c2, c3 = st.columns(3)
    method = c1.radio("Projection", ["PCA", "t-SNE"], horizontal=True)
    limit = c2.slider("Max points", 50, 3000, 500, step=50)
    sample = svc.sample_embeddings(name, limit)
    X = sample["embeddings"]
    n = len(sample["ids"])
    if n < 3 or X.size == 0:
        st.info("Need at least 3 records with embeddings to draw a map.")
        return
    if not np.any(X.std(axis=0) > 1e-12):
        st.warning("All vectors are identical (probably zero placeholders), "
                   "so there is nothing meaningful to plot yet.")
        return

    metas = [m or {} for m in sample["metadatas"]]
    keys = sorted({k for m in metas for k, v in m.items() if isinstance(v, (str, bool, int))})
    color_by = c3.selectbox("Colour by", ["(none)"] + keys)

    XY = _compute(tuple(sample["ids"]), np.ascontiguousarray(X).tobytes(), X.shape, method)
    df = pd.DataFrame({"x": XY[:, 0], "y": XY[:, 1], "id": sample["ids"],
                       "preview": [(d or "")[:120].replace("\n", " ⏎ ") for d in sample["documents"]]})
    if color_by != "(none)":
        df[color_by] = [str(m.get(color_by, "—")) for m in metas]
    fig = px.scatter(df, x="x", y="y", color=None if color_by == "(none)" else color_by,
                     hover_data={"id": True, "preview": True, "x": False, "y": False})
    fig.update_traces(marker=dict(size=9, opacity=0.85))
    fig.update_layout(height=560, margin=dict(t=20), xaxis_title=None, yaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)
    st.caption(f"{n} points · {X.shape[1]} dimensions → 2D with {method}. "
               "Nearby points have similar embeddings.")
