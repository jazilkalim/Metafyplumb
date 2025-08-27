FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System deps for sentence-transformers/PyMuPDF if needed
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

# Copy only the API service and src code
COPY api_service/requirements.txt /app/requirements.txt
RUN pip install -r /app/requirements.txt

# Copy only the API service and its embedded src
COPY api_service /app/api_service

EXPOSE 8080

CMD ["uvicorn", "api_service.main:app", "--host", "0.0.0.0", "--port", "8080"]


