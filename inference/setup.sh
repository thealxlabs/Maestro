#!/bin/bash
set -e

echo "==> Setting up Lumen on your Mac..."

# Install Ollama
if ! command -v ollama &> /dev/null; then
  echo "==> Installing Ollama..."
  brew install ollama
else
  echo "==> Ollama already installed"
fi

# Download GGUF
if [ ! -f ~/lumen-q4.gguf ]; then
  echo "==> Downloading Lumen GGUF (~4.4GB)..."
  curl -L -o ~/lumen-q4.gguf "https://huggingface.co/alxstuff/Lumen-7b-v2/resolve/main/lumen-q4.gguf"
else
  echo "==> GGUF already downloaded"
fi

# Create Modelfile
echo "==> Creating Modelfile..."
cat > ~/Lumen.Modelfile << 'EOF'
FROM /Users/$USER/lumen-q4.gguf
SYSTEM "You are Lumen, an agentic AI coding assistant built by Alexander (TheAlxLabs). You run inside Conductor. You have tools: run_shell, read_file, write_file, conductor_plugin. Think step-by-step. Use tools to verify."
PARAMETER temperature 0.3
PARAMETER num_ctx 4096
EOF

# Replace $USER with actual username
sed -i '' "s/\$USER/$USER/g" ~/Lumen.Modelfile

# Start Ollama
echo "==> Starting Ollama..."
ollama serve &>/dev/null &
sleep 3

# Import model
echo "==> Importing Lumen into Ollama..."
ollama rm lumen 2>/dev/null || true
ollama create lumen -f ~/Lumen.Modelfile

echo ""
echo "✅ Lumen is ready!"
echo ""
echo "Run: ollama run lumen"
echo "Or:  conductor run lumen ping"
