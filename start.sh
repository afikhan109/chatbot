#!/bin/bash
set -e

echo "========================================="
echo "  🤖 Starting Ollama Chatbot"
echo "========================================="
echo ""

# Start Ollama server in the background
echo "🔧 Starting Ollama server..."
ollama serve &
OLLAMA_PID=$!

# Wait for Ollama to be ready
echo "⏳ Waiting for Ollama server to initialize..."
MAX_RETRIES=30
RETRY_COUNT=0

until curl -s http://localhost:11434/api/tags > /dev/null 2>&1; do
    RETRY_COUNT=$((RETRY_COUNT + 1))
    if [ $RETRY_COUNT -ge $MAX_RETRIES ]; then
        echo "❌ Ollama server failed to start after $MAX_RETRIES attempts."
        exit 1
    fi
    echo "   Attempt $RETRY_COUNT/$MAX_RETRIES..."
    sleep 2
done

echo "✅ Ollama server is running!"
echo ""

# Pull the model if not already present
echo "📥 Checking for tinyllama model..."
if ! ollama list | grep -q "tinyllama"; then
    echo "📥 Pulling tinyllama model (this may take a few minutes on first run)..."
    ollama pull tinyllama
    echo "✅ Model pulled successfully!"
else
    echo "✅ tinyllama model already available."
fi

echo ""
echo "========================================="
echo "  🚀 Starting Web Application"
echo "  🌐 URL: http://localhost:5000"
echo "========================================="
echo ""

# Determine mode from environment variable
MODE=${CHATBOT_MODE:-serverless}

if [ "$MODE" = "cli" ]; then
    echo "🖥️ Running in CLI mode..."
    python chatbot.py

elif [ "$MODE" = "web" ]; then
    echo "🌐 Running in Web mode..."
    python app.py

else
    echo "⚡ Running in RunPod Serverless mode..."
    python handler.py
fi

# Cleanup
kill $OLLAMA_PID 2>/dev/null