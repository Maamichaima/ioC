import json

import pandas as pd
import streamlit as st

from components.collections import where_filter


def render(svc, name: str) -> None:
    st.subheader("Semantic search")
    st.caption("Read-only: the query is embedded in memory with all-MiniLM-L6-v2 "
               "and compared to the stored vectors. Nothing is written.")
    query = st.text_input("Ask in natural language", placeholder="where is the salary stored?")
    k = st.slider("Number of results (k)", 1, 20, 5)
    where = where_filter(svc, name, "search")
    if not query:
        return
    try:
        with st.spinner("Searching…"):
            results = svc.search(name, query, k, where)
    except Exception as e:
        st.error(str(e))
        return

    if results and all(abs(r["distance"] - results[0]["distance"]) < 1e-9 for r in results) and len(results) > 1:
        st.warning("All results have the same score. The stored vectors may be placeholders "
                   "(for example all zeros), so ranking is meaningless until real embeddings are stored.")

    st.dataframe(pd.DataFrame([{"rank": i + 1, "id": r["id"],
                                "similarity": round(r["similarity"], 4),
                                "distance": round(r["distance"], 4)}
                               for i, r in enumerate(results)]),
                 hide_index=True, use_container_width=True)
    for i, r in enumerate(results, 1):
        with st.expander(f"#{i} · {r['id']} · similarity {r['similarity']:.3f}", expanded=i == 1):
            st.code(r["document"] or "")
            st.caption(json.dumps(r["metadata"], ensure_ascii=False))
