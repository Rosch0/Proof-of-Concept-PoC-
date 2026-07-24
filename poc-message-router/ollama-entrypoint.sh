#!/bin/bash
# Ollama entrypoint script
# Starts the server, waits for it to be ready, then pulls the model.

set -e

MODEL_NAME="${OLLAMA_MODEL:-qwen2.5:3b}"

echo "=== Starting Ollama server ==="
/bin/ollama serve &
pid=$!

echo "=== Waiting for Ollama to become ready ==="
until ollama list > /dev/null 2>&1; do
    sleep 2
    echo "... still waiting for Ollama API"
done
echo "=== Ollama is ready ==="

# Pull model only if not already present
if ollama list | grep -q "${MODEL_NAME}"; then
    echo "=== Model '${MODEL_NAME}' already present, skipping pull ==="
else
    echo "=== Pulling model: ${MODEL_NAME} ==="
    ollama pull "${MODEL_NAME}"
    echo "=== Model '${MODEL_NAME}' pulled successfully ==="
fi

echo "=== Ollama is fully initialized and serving ==="

# Keep container alive
wait $pid
