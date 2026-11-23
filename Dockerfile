FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7860

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install lightweight PyTorch CPU build to avoid heavy CUDA bloat
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Install application requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application and dataset dependencies
COPY app ./app
COPY Kisaan_Dost_Data ./Kisaan_Dost_Data

# Create working data directories with full read/write permissions
RUN mkdir -p data app_data reports uploads && chmod -R 777 data app_data reports uploads

# Expose Hugging Face Spaces (7860) and standard cloud port (8000)
EXPOSE 7860 8000

# Dynamically bind to cloud-injected PORT (Hugging Face=7860, Render/Railway/AWS=custom)
CMD ["sh", "-c", "uvicorn app.backend.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
