import pandas as pd
import plotly.express as px
import streamlit as st


def render(svc, cols: list[dict]) -> None:
    total = sum(c["count"] for c in cols)
    a, b, c = st.columns(3)
    a.metric("Collections", len(cols))
    b.metric("Total records", f"{total:,}")
    c.metric("Largest collection", max((x["count"] for x in cols), default=0))

    if not cols:
        st.info("The database has no collections yet.")
        return

    df = pd.DataFrame(cols).rename(columns={"name": "Collection", "count": "Documents"})
    left, right = st.columns([3, 2])
    with left:
        fig = px.bar(df, x="Collection", y="Documents", text="Documents")
        fig.update_traces(marker_color="#4f8cff", textposition="outside")
        fig.update_layout(height=340, margin=dict(t=20, b=20), yaxis_title=None)
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.dataframe(df, hide_index=True, use_container_width=True)
    st.caption(f"Source: {svc.describe()}")
