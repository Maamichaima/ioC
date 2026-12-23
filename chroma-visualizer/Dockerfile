FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HOME=/home/viz \
    STREAMLIT_SERVER_PORT=8501

RUN useradd --create-home --uid 1000 viz
WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

# Download the query-embedding model (all-MiniLM-L6-v2, ONNX) once at build time,
# so semantic search works without internet afterwards.
# USER viz
# RUN python -c "from chromadb.utils.embedding_functions import DefaultEmbeddingFunction as D; D()(['warm up'])"

COPY --chown=viz:viz . /app

EXPOSE 8501
HEALTHCHECK --interval=15s --timeout=5s --start-period=30s --retries=5 \
  CMD python -c "import os,urllib.request as u; u.urlopen('http://localhost:%s/_stcore/health' % os.environ.get('STREAMLIT_SERVER_PORT','8501'), timeout=3)"

CMD ["sh", "-c", "streamlit run app.py --server.port=${STREAMLIT_SERVER_PORT:-8501}"]
