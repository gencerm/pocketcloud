# --- pocketcloud container image ---
FROM python:3.13-slim

# Python: no .pyc files, logs go straight to stdout (kubectl logs)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 1) Dependencies first: this layer is cached until requirements.txt changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2) Application code
COPY app/ app/

# 3) Run as a non-root user; /data is where files are stored (PVC in K8s)
RUN useradd --uid 10001 --no-create-home appuser \
    && mkdir /data && chown 10001:10001 /data
USER 10001
ENV PC_DATA_DIR=/data

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
