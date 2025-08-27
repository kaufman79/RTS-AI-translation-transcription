#!/bin/bash
# Streamlit App Launcher Script

cd "$(dirname "$0")"

# Add Homebrew to PATH if it exists
if [ -d "/opt/homebrew/bin" ]; then
    export PATH="/opt/homebrew/bin:$PATH"
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run setup first."
    exit 1
fi

# Suppress TK deprecation warning and activate virtual environment
export TK_SILENCE_DEPRECATION=1
source venv/bin/activate

echo "🚀 Starting RTS Lecture Translation (Streamlit)..."
echo "Opening browser at: http://localhost:8501"
echo "Press Ctrl+C to stop the server"
echo ""

# Skip the email prompt automatically
echo "" | streamlit run streamlit_app.py