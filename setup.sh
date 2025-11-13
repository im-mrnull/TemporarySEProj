#!/bin/bash

# Quick Start Script for Expense Approval Chatbot

echo "=================================="
echo "Expense Approval Chatbot Setup"
echo "=================================="
echo ""

# Check Python version
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.7 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✅ Python $PYTHON_VERSION found"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
cd backend
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi
echo ""

# Initialize database
echo "Initializing database..."
python3 database.py

if [ $? -eq 0 ]; then
    echo "✅ Database initialized"
else
    echo "❌ Failed to initialize database"
    exit 1
fi
echo ""

echo "=================================="
echo "✅ Setup Complete!"
echo "=================================="
echo ""
echo "To start the application:"
echo ""
echo "1. Start the backend server:"
echo "   cd backend"
echo "   python3 app.py"
echo ""
echo "2. Open frontend/index.html in your browser"
echo "   Or run: cd frontend && python3 -m http.server 8000"
echo ""
echo "Test accounts:"
echo "  - john / password123 (employee)"
echo "  - alice / password123 (manager)"
echo "  - admin / admin123 (admin)"
echo ""
echo "=================================="
