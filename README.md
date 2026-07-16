# 🎓 Adhi College Smart Chatbot System

A production-grade, role-based academic chatbot system built with FastAPI, MongoDB, and modern web technologies. Features intelligent day order management, multilingual support, and comprehensive academic operations automation.

## 🌟 Features

### Core Capabilities
- **Role-Based Authentication**: Separate admin and student portals with JWT security
- **Intelligent Day Order System**: 
  - Automatic calculation based on working days
  - Saturday working day (doesn't increment day order)
  - Sunday automatic holidays
  - Admin override support
  - Holiday management
- **Smart Chatbot**: 
  - Natural language processing
  - Tamil/English support
  - Intent-based responses
  - Context-aware conversations
- **Study Notes Management**:
  - Automatic versioning (never deletes old versions)
  - Fuzzy search with abbreviation support
  - Unit-wise organization
- **Timetable System**:
  - Day order based (not weekday)
  - Excel import support
  - Period-wise scheduling
- **Notification System**:
  - Auto-expiry based on date
  - Session-based read tracking
  - No cron jobs required

### Admin Features
- 🏖️ Announce holidays (department/year specific or college-wide)
- 🔄 Set day order overrides for any date
- 📚 Upload study notes (PDF, PPT, DOC) with versioning
- 📅 Upload timetables from Excel
- 📖 Manage academic spells (semesters)
- 👨‍🎓 View all students

### Student Features
- 💬 Chat with AI assistant
- 📅 View timetable
- 📚 Search and download notes
- 🔔 Receive real-time notifications
- 🌐 Multilingual queries (Tamil/English)

## 🛠️ Tech Stack

- **Backend**: Python 3.9+, FastAPI
- **Database**: MongoDB (local)
- **Authentication**: JWT tokens
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **NLP**: Rule-based + Fuzzy matching
- **File Processing**: openpyxl (Excel), python-multipart

## 📁 Project Structure

```
adhi-college-chatbot/
├── app/
│   ├── api/                    # API routes
│   │   ├── auth.py            # Authentication endpoints
│   │   ├── admin.py           # Admin endpoints
│   │   ├── student.py         # Student endpoints
│   │   └── dependencies.py    # Auth dependencies
│   ├── core/                   # Core configuration
│   │   ├── config.py          # Settings
│   │   └── security.py        # JWT utilities
│   ├── db/                     # Database
│   │   ├── connection.py      # MongoDB connection
│   │   └── init_db.py         # Database initialization
│   ├── models/                 # Pydantic models
│   │   └── schemas.py         # Request/response schemas
│   ├── services/               # Business logic
│   │   ├── chatbot_service.py # NLP and chat logic
│   │   ├── day_order_service.py # Day order calculations
│   │   ├── notes_service.py   # Notes management
│   │   ├── notification_service.py # Notifications
│   │   └── timetable_service.py # Timetable management
│   └── utils/                  # Utilities
├── static/                     # Static assets
│   ├── css/
│   │   └── style.css          # Main stylesheet
│   └── js/
│       ├── admin-login.js
│       ├── student-login.js
│       ├── admin-dashboard.js
│       └── student-dashboard.js
├── templates/                  # HTML templates
│   ├── index.html
│   ├── admin_login.html
│   ├── student_login.html
│   ├── admin_dashboard.html
│   └── student_dashboard.html
├── uploads/                    # File uploads
│   ├── notes/
│   └── timetables/
├── main.py                     # Application entry point
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
└── README.md                   # This file
```

## 🚀 Installation & Setup

### Prerequisites
- Python 3.9 or higher
- MongoDB 4.4 or higher
- pip (Python package manager)

### Step 1: Install MongoDB

**Ubuntu/Debian:**
```bash
sudo apt-get install mongodb
sudo systemctl start mongodb
sudo systemctl enable mongodb
```

**macOS:**
```bash
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb-community
```

**Windows:**
Download and install from [MongoDB Official Website](https://www.mongodb.com/try/download/community)

### Step 2: Clone or Extract Project

```bash
# If you have the folder, navigate to it
cd adhi-college-chatbot
```

### Step 3: Create Virtual Environment (Recommended)

```bash
python -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Edit the `.env` file if needed (default values work for local development):

```env
MONGODB_URI=mongodb://localhost:27017/
DATABASE_NAME=adhi_college_db
JWT_SECRET_KEY=your-secret-key-change-in-production-min-32-chars-long
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

### Step 6: Run the Application

```bash
python main.py
```

The application will:
1. Connect to MongoDB
2. Initialize database collections
3. Seed sample data (if database is empty)
4. Start the server on `http://localhost:8000`

## 🎯 Usage

### Access the Application

Open your browser and navigate to:
- **Home**: http://localhost:8000
- **Admin Login**: http://localhost:8000/admin/login
- **Student Login**: http://localhost:8000/student/login

### Demo Credentials

**Admin:**
- Username: `admin`
- Password: `admin123`

**Students:**
- Roll Number: `21CS001` (CSE Year 3)
- Roll Number: `21CS002` (CSE Year 3)
- Roll Number: `21IT001` (IT Year 3)
- Roll Number: `21ECE001` (ECE Year 3)
- Password: `student123` (for all)

## 📚 API Documentation

FastAPI provides automatic API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔧 Admin Operations

### 1. Announce Holiday

Navigate to Admin Dashboard → Holiday Management → Announce Holiday

- Select date
- Enter reason
- Optionally specify department and year
- Students will receive notification

### 2. Set Day Order Override

Navigate to Admin Dashboard → Day Order Override → Set Override

- Select target date
- Enter day order (1-5)
- Provide reason
- Override applies for one day only

### 3. Upload Study Notes

Navigate to Admin Dashboard → Study Notes → Upload Notes

- Fill in department, year, spell, subject
- Optionally specify unit
- Upload file (PDF, PPT, DOC)
- System automatically versions the notes

### 4. Upload Timetable

Navigate to Admin Dashboard → Timetable Management → Upload Timetable

**Excel Format:**
- Create sheets named: "Day Order 1", "Day Order 2", etc.
- Columns: Period | Subject | Subject Code | Faculty
- Example:

| Period | Subject | Subject Code | Faculty |
|--------|---------|--------------|---------|
| 1 | Compiler Design | CS501 | Dr. Ramesh |
| 2 | DBMS | CS502 | Dr. Lakshmi |

### 5. Create Spell (Semester)

Navigate to Admin Dashboard → Spell Management → Create Spell

- Enter spell name (e.g., "Semester 5")
- Select department and year
- Set start and end dates
- Configure day order settings

## 💬 Student Operations

### Chat with Assistant

Ask natural language questions in English or Tamil:

**Timetable Queries:**
- "What's today's timetable?"
- "Show me tomorrow's schedule"
- "இன்றைய டைம் டேபிள் என்ன?" (Tamil)

**Day Order Queries:**
- "Which day order is it?"
- "What's tomorrow's day order?"
- "டே ஆர்டர் என்ன?" (Tamil)

**Notes Queries:**
- "DBMS notes"
- "OS unit 2 notes"
- "Database Management Systems"

**Holiday Queries:**
- "Is tomorrow a holiday?"
- "நாளை விடுமுறையா?" (Tamil)

### Download Notes

1. Click "Download Notes" button
2. Browse available notes by subject
3. Click download on desired notes

### View Timetable

1. Click "View Timetable"
2. See current day order's schedule
3. Shows all periods with faculty information

## 🧪 Testing the System

### Test Day Order Logic

1. Login as admin
2. Check current day order via student chatbot
3. Announce a holiday for tomorrow
4. Verify day order doesn't increment
5. Set an override for a specific date
6. Verify override takes precedence

### Test Notes Versioning

1. Upload notes for "DBMS Unit 1"
2. Upload again with same details
3. Verify version increments to 2
4. Check that old version still exists in database
5. Only latest version shown to students

### Test Notifications

1. Announce holiday as admin
2. Login as student
3. Verify notification appears in chat
4. Notification expires after holiday date
5. Not shown again in same session

## 📊 Day Order Calculation Rules

The system follows these exact rules:

1. **Sunday**: Always a holiday (no day order)
2. **Saturday**: Working day but does NOT increment day order (uses previous day order)
3. **Holidays**: Declared holidays freeze day order
4. **Overrides**: Admin overrides take precedence over all automatic calculations
5. **Normal Days**: Monday-Friday increment day order (cycling 1→2→3→4→5→1)

### Example Scenario:

```
Monday: Day Order 1
Tuesday: Day Order 2
Wednesday: HOLIDAY (declared) → No day order
Thursday: Day Order 3 (continues from Tuesday)
Friday: Day Order 4
Saturday: Day Order 4 (same as Friday, doesn't increment)
Sunday: Holiday
Monday: Day Order 5 (continues rotation)
```

## 🔐 Security Features

- JWT token-based authentication
- Password hashing with bcrypt
- Role-based access control
- Token expiration (24 hours default)
- Protected API endpoints
- File upload validation

## 🐛 Troubleshooting

### MongoDB Connection Error
```bash
# Check if MongoDB is running
sudo systemctl status mongodb

# Start MongoDB if not running
sudo systemctl start mongodb
```

### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000

# Kill the process or change port in main.py
```

### Module Import Errors
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## 🔄 Data Persistence

- All data stored in MongoDB
- Files stored in local filesystem (`uploads/` directory)
- Database persists between application restarts
- To reset: Drop database and restart application

## 🎓 Educational Use

This system is designed for:
- College project demonstrations
- Viva presentations
- Learning backend development
- Understanding chatbot systems
- Academic research

## 📝 Future Enhancements

Potential improvements:
- [ ] Multi-file notes upload
- [ ] Push notifications
- [ ] Mobile app
- [ ] Advanced analytics dashboard
- [ ] Email integration
- [ ] Attendance tracking
- [ ] Exam schedule management

## 👥 Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation
3. Check application logs
4. Verify MongoDB connection

## 📄 License

This project is created for educational purposes.

## ✅ System Requirements

- **Python**: 3.9+
- **MongoDB**: 4.4+
- **RAM**: 2GB minimum
- **Storage**: 500MB minimum
- **OS**: Windows, macOS, or Linux

---

**Created for Adhi College - Smart Academic Assistant**

*Built with ❤️ using FastAPI, MongoDB, and modern web technologies*
