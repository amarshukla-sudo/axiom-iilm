# ============================================================
#  AXIOM — Hugging Face Spaces Dockerfile
#  Developed by Dr. Amar Shukla, IILM University
# ============================================================

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (for Docker layer caching)
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy all app files
COPY app.py .
COPY axiom_ui.html .

# Hugging Face Spaces uses port 7860
EXPOSE 7860

# Environment variables (actual values set in HF Space Secrets)
ENV PORT=7860
ENV PYTHONUNBUFFERED=1

# Run the app
CMD ["python", "app.py"]
