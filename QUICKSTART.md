# 🚀 Quick Start Guide - Adhi College Smart Chatbot

## Installation in 5 Steps

### Step 1: Install MongoDB
**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install mongodb
sudo systemctl start mongodb
```

**macOS:**
```bash
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb-community
```

**Windows:**
Download from: https://www.mongodb.com/try/download/community

### Step 2: Extract & Navigate
```bash
cd adhi-college-chatbot
```

### Step 3: Create Virtual Environment (Optional but Recommended)
```bash
python3 -m venv venv

# Linux/Mac:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Run Application

**Option A - Using Scripts:**
```bash
# Linux/Mac:
./run.sh

# Windows:
run.bat
```

**Option B - Direct:**
```bash
python main.py
```

## Access the Application

Open browser: **http://localhost:8000**

### Login Credentials

**Admin:**
- Username: `admin`
- Password: `admin123`

**Student:**
- Roll Number: `21CS001`
- Password: `student123`

## Quick Test

1. **Test Chatbot:**
   - Login as student
   - Ask: "What's today's timetable?"
   - Ask: "Which day order is it?"
   - Ask: "DBMS notes"

2. **Test Admin:**
   - Login as admin
   - Try announcing a holiday
   - Upload a sample note
   - View all students

## Generate Sample Timetable

```bash
python generate_sample_timetable.py
```

This creates a sample Excel file you can upload from admin dashboard.

## Troubleshooting

**MongoDB not running?**
```bash
sudo systemctl status mongodb
sudo systemctl start mongodb
```

**Port 8000 in use?**
```bash
# Change port in main.py:
uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
```

**Module not found?**
```bash
pip install -r requirements.txt --force-reinstall
```

## Project Structure

```
adhi-college-chatbot/
├── main.py              # Start here
├── requirements.txt     # Dependencies
├── README.md           # Full documentation
├── app/                # Backend code
├── templates/          # HTML files
├── static/             # CSS, JS
└── uploads/            # Uploaded files
```

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Key Features to Demo

✅ Day order calculation with Saturday/Sunday logic
✅ Admin override system
✅ Holiday management
✅ Multilingual chatbot (Tamil/English)
✅ Fuzzy notes search
✅ Automatic notes versioning
✅ Auto-expiring notifications
✅ Excel timetable import

## Need Help?

1. Check README.md for detailed documentation
2. Check PROJECT_SUMMARY.md for technical details
3. View logs in console for errors
4. Check MongoDB connection first

---

**Happy Testing! 🎓**
