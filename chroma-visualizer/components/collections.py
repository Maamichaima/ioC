import json

import pandas as pd
import streamlit as st


def where_filter(svc, name: str, key_prefix: str) -> dict | None:
    """Sidebar-free metadata filter (equality on one key). Returns a Chroma `where`."""
    catalog = svc.metadata_catalog(name)
    if not catalog:
        return None
    c1, c2 = st.columns(2)
    key = c1.selectbox("Filter by metadata key", ["(none)"] + list(catalog),
                       key=f"{key_prefix}_k")
    if key == "(none)":
        return None
    values = catalog[key]
    if len(values) > 500:
        raw = c2.text_input("Value", key=f"{key_prefix}_v")
        return {key: raw} if raw else None
    value = c2.selectbox("Value", values, key=f"{key_prefix}_v2")
    return {key: value}


def render(svc, name: str) -> None:
    st.subheader(f"Collection: {name}")
    total = svc.count(name)
    dim, space = svc.dimension(name), svc.space(name)
    a, b, c = st.columns(3)
    a.metric("Records", f"{total:,}")
    b.metric("Embedding dimensions", dim if dim else "n/a")
    c.metric("Distance metric", space)

    where = where_filter(svc, name, "col")
    matched = svc.count(name, where) if where else total

    p1, p2, p3 = st.columns([1, 1, 2])
    size = p1.selectbox("Rows per page", [10, 25, 50, 100], index=1)
    pages = max(1, -(-matched // size))
    page = p2.number_input("Page", 1, pages, 1)
    show_emb = p3.checkbox("Show embeddings (first 6 values)")
    st.caption(f"{matched:,} matching records · page {page} of {pages}")

    data = svc.fetch(name, size, (page - 1) * size, where, embeddings=show_emb)
    rows = []
    for i, (rid, doc, meta) in enumerate(zip(data["ids"], data["documents"], data["metadatas"])):
        row = {"id": rid,
               "document": (doc or "")[:200],
               "metadata": json.dumps(meta, ensure_ascii=False)}
        if show_emb and data.get("embeddings") is not None:
            vec = data["embeddings"][i]
            row["embedding"] = f"[{', '.join(f'{x:.3f}' for x in vec[:6])}, …] ({len(vec)}d)"
        rows.append(row)
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
