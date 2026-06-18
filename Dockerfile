# =============================================================
# Dockerfile for Ollama Chatbot
# Pulls and runs a small model (tinyllama) inside the container
# =============================================================

FROM ubuntu:22.04

# Prevent interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV OLLAMA_HOST=0.0.0.0:11434
ENV CHATBOT_MODE=serverless

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    curl \
    ca-certificates \
    zstd \
    && rm -rf /var/lib/apt/lists/*

# Install Ollama
RUN curl -fsSL https://ollama.com/install.sh | bash

# Set working directory
WORKDIR /app

# Copy requirements first (for Docker cache optimization)
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Pre-pull the tinyllama model during build
# This makes the container ready to use immediately
RUN ollama serve & \
    SERVER_PID=$! && \
    sleep 10 && \
    echo "Pulling tinyllama model..." && \
    ollama pull tinyllama && \
    echo "Model pulled successfully!" && \
    kill $SERVER_PID && \
    wait $SERVER_PID 2>/dev/null || true

# Copy application code
COPY chatbot.py .
COPY app.py .
COPY handler.py .
COPY start.sh .

# Make startup script executable
RUN chmod +x start.sh

# Expose ports
# 5000 = Flask web app
# 11434 = Ollama API
EXPOSE 5000
EXPOSE 11434

# Health check
# HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
 #   CMD curl -f http://localhost:5000/health || exit 1

# Start the application
CMD ["./start.sh"]
