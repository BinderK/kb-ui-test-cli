#!/bin/bash

# UI Test CLI Setup Script
echo "🚀 Setting up UI Test CLI..."

# Get conda environment name from parameter or environment variable
CONDA_ENV=${1:-${CONDA_ENV_NAME:-"your-env-name"}}

# Check if conda is available
if command -v conda &> /dev/null; then
    echo "🐍 Conda detected. Activating $CONDA_ENV environment..."
    
    # Check if the environment exists
    if conda env list | grep -q "^$CONDA_ENV "; then
        conda activate $CONDA_ENV
        echo "✅ Activated $CONDA_ENV environment"
    else
        echo "⚠️  Environment '$CONDA_ENV' not found. Available environments:"
        conda env list
        echo ""
        echo "Please specify a valid environment name:"
        echo "  ./setup.sh your-actual-env-name"
        echo "  or set CONDA_ENV_NAME=your-actual-env-name"
        echo ""
        echo "Note: 'your-env-name' is just a placeholder. Use your actual environment name."
        exit 1
    fi
elif command -v python3 &> /dev/null; then
    echo "✅ Python 3 detected"
else
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check if pip is installed
if ! command -v pip &> /dev/null; then
    echo "❌ pip is required but not installed."
    exit 1
fi

echo "✅ Python and pip are available"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
playwright install

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "🔑 Creating .env file from template..."
    cp env.example .env
    echo "⚠️  Please edit .env file and add your OpenAI API key"
    echo "   Get your API key from: https://platform.openai.com/api-keys"
else
    echo "✅ .env file already exists"
fi

# Make the CLI executable
chmod +x ui_test_cli.py

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your OpenAI API key"
echo "2. Run a test: python ui_test_cli.py examples/example_test.txt"
echo "3. See all options: python ui_test_cli.py --help"
echo "4. Source code is now organized in src/ui_test_cli/"
echo ""
echo "📚 Read README.md for detailed usage instructions"
echo "📁 Check examples/ folder for test examples"
echo "📖 See docs/ folder for developer documentation"
echo ""
echo "💡 Usage: ./setup.sh [environment-name]"
echo "   or set CONDA_ENV_NAME=your-actual-env-name"
echo "   Note: 'your-env-name' is just a placeholder"
