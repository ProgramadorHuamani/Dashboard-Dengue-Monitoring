FROM python:3.12-slim

# Set environment variables for optimized python container execution
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8501

WORKDIR /app

# Install system dependencies (curl for healthcheck, build-essential for wheels)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy and install python dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files (refer to .dockerignore for excluded files)
COPY src/ /app/src/
COPY app.py /app/app.py

# Expose Streamlit default port
EXPOSE 8501

# Add container health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Start the application headlessly
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
