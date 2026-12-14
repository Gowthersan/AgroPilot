FROM python:3.11-slim AS gateway

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1
ENV USE_TF=0

WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt
COPY app ./app
RUN mkdir -p uploads && chown nobody:nogroup uploads
USER nobody
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM gateway AS inference-smoke
CMD ["uvicorn", "app.inference_server:app", "--host", "0.0.0.0", "--port", "8000"]

FROM gateway AS rag
USER root
RUN pip install "psycopg[binary]>=3.2,<4"
USER nobody
CMD ["uvicorn", "app.rag_server:app", "--host", "0.0.0.0", "--port", "8000"]

FROM gateway AS inference
USER root
COPY requirements-ml.txt ./
RUN pip install --upgrade pip \
    && pip install --index-url https://download.pytorch.org/whl/cpu "torch==2.12.0+cpu" "torchvision==0.27.0+cpu" \
    && pip install -r requirements-ml.txt

COPY scripts/verify_models.py ./scripts/verify_models.py
COPY scripts/training/classifier.py ./scripts/training/classifier.py
RUN mkdir -p uploads models
USER nobody
CMD ["uvicorn", "app.inference_server:app", "--host", "0.0.0.0", "--port", "8000"]
