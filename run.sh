#!/bin/bash

echo "=================================================="
echo "🎓 Adhi College Smart Chatbot System"
echo "=================================================="
echo ""

# Check if MongoDB is running
echo "Checking MongoDB..."
if ! pgrep -x "mongod" > /dev/null; then
    echo "⚠️  MongoDB is not running!"
    echo "Please start MongoDB first:"
    echo "  Ubuntu/Debian: sudo systemctl start mongodb"
    echo "  macOS: brew services start mongodb-community"
    echo ""
    read -p "Press Enter after starting MongoDB, or Ctrl+C to exit..."
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Checking dependencies..."
pip install -q -r requirements.txt

echo ""
echo "=================================================="
echo "🚀 Starting Application..."
echo "=================================================="
echo ""
echo "Access the application at:"
echo "  🏠 Home: http://localhost:8000"
echo "  🔐 Admin: http://localhost:8000/admin/login"
echo "  👨‍🎓 Student: http://localhost:8000/student/login"
echo ""
echo "Demo Credentials:"
echo "  Admin - username: admin, password: admin123"
echo "  Student - roll: 21CS001, password: student123"
echo ""
echo "Press Ctrl+C to stop the server" 
echo "=================================================="
echo ""

# Run the application
python main.py
