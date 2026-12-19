FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY backend/pyproject.toml /app/backend/pyproject.toml
COPY backend/README.md /app/backend/README.md
COPY backend/src /app/backend/src
RUN pip install --no-cache-dir --no-deps -e /app/backend && \
    pip install --no-cache-dir "fastapi>=0.168.3,<0.169" "uvicorn[standard]>=0.40,<1" \
    "python-multipart>=0.0.20,<1" "numpy>=2.0,<3" "nibabel>=5.3,<6" "Pillow>=11,<13" "pydantic>=2.10,<3" "python-dotenv>=1.0,<2"
ENV MEDSIGHT_STORAGE_DIR=/app/data/storage
EXPOSE 8000
CMD ["uvicorn", "medsight.main:app", "--app-dir", "/app/backend/src", "--host", "0.0.0.0", "--port", "8000"]
