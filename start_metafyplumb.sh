#!/bin/bash

echo "🔧 MetafyPlumb AI Assistant - Unix/Linux/macOS Startup Script"
echo "=============================================================="
echo

# Check if virtual environment exists
if [ ! -f ".venv/bin/activate" ]; then
    echo "❌ Virtual environment not found!"
    echo
    echo "Please run the setup first:"
    echo "python setup.py"
    echo
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source .venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo
    echo "Please create .env file with your API keys:"
    echo "cp env_template.txt .env"
    echo
    echo "Then edit .env with your API keys."
    exit 1
fi

echo "✅ Environment ready!"
echo
echo "🚀 Starting MetafyPlumb AI Assistant..."
echo "🌐 Web Interface will be available at: http://localhost:8000"
echo
echo "Press Ctrl+C to stop the application"
echo

# Start the Chainlit app
chainlit run src/ai_companion/interfaces/chainlit/app.py --port 8000
