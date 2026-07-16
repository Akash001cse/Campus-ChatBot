from datetime import datetime, timedelta
from app.db.connection import get_database, COLLECTIONS
from app.core.security import get_password_hash


def initialize_database():
    """Initialize database with collections and indexes"""
    db = get_database()
    
    # Create collections if they don't exist
    existing_collections = db.list_collection_names()
    
    for collection_name in COLLECTIONS.values():
        if collection_name not in existing_collections:
            db.create_collection(collection_name)
            print(f"✓ Created collection: {collection_name}")
    
    # Create indexes
    db[COLLECTIONS["students"]].create_index("roll_number", unique=True)
    db[COLLECTIONS["admins"]].create_index("username", unique=True)
    db[COLLECTIONS["spells"]].create_index([("department", 1), ("year", 1), ("spell_name", 1)])
    db[COLLECTIONS["timetables"]].create_index([("spell_id", 1), ("day_order", 1)])
    db[COLLECTIONS["notes"]].create_index([("department", 1), ("year", 1), ("subject", 1)])
    db[COLLECTIONS["notifications"]].create_index([("department", 1), ("year", 1), ("created_at", -1)])
    
    print("✓ Database indexes created")


def seed_sample_data():
    """Seed sample data for demo"""
    db = get_database()
    
    # Check if data already exists
    if db[COLLECTIONS["admins"]].count_documents({}) > 0:
        print("⚠ Sample data already exists. Skipping seeding.")
        return
    
    print("→ Seeding sample data...")
    
    # 1. Create Admin
    admin_data = {
        "username": "admin",
        "password_hash": get_password_hash("admin123"),
        "email": "admin@adhicollege.edu",
        "full_name": "System Administrator",
        "created_at": datetime.utcnow()
    }
    db[COLLECTIONS["admins"]].insert_one(admin_data)
    print("✓ Admin created (username: admin, password: admin123)")
    
    # 2. Create Sample Students
    students = [
        {
            "roll_number": "21CS001",
            "password_hash": get_password_hash("student123"),
            "full_name": "Arun Kumar",
            "department": "CSE",
            "year": 3,
            "email": "21cs001@adhicollege.edu",
            "phone": "9876543210",
            "created_at": datetime.utcnow()
        },
        {
            "roll_number": "21CS002",
            "password_hash": get_password_hash("student123"),
            "full_name": "Priya Selvam",
            "department": "CSE",
            "year": 3,
            "email": "21cs002@adhicollege.edu",
            "phone": "9876543211",
            "created_at": datetime.utcnow()
        },
        {
            "roll_number": "21IT001",
            "password_hash": get_password_hash("student123"),
            "full_name": "Rajesh Babu",
            "department": "IT",
            "year": 3,
            "email": "21it001@adhicollege.edu",
            "phone": "9876543212",
            "created_at": datetime.utcnow()
        },
        {
            "roll_number": "21ECE001",
            "password_hash": get_password_hash("student123"),
            "full_name": "Lakshmi Devi",
            "department": "ECE",
            "year": 3,
            "email": "21ece001@adhicollege.edu",
            "phone": "9876543213",
            "created_at": datetime.utcnow()
        }
    ]
    db[COLLECTIONS["students"]].insert_many(students)
    print(f"✓ Created {len(students)} sample students (password: student123)")
    
    # 3. Create Sample Spells (Semesters)
    today = datetime.utcnow()
    
    spells = [
        {
            "spell_name": "Semester 5",
            "department": "CSE",
            "year": 3,
            "start_date": today - timedelta(days=30),
            "end_date": today + timedelta(days=120),
            "start_day_order": 1,
            "total_day_orders": 5,
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "spell_name": "Semester 5",
            "department": "IT",
            "year": 3,
            "start_date": today - timedelta(days=30),
            "end_date": today + timedelta(days=120),
            "start_day_order": 1,
            "total_day_orders": 5,
            "is_active": True,
            "created_at": datetime.utcnow()
        },
        {
            "spell_name": "Semester 5",
            "department": "ECE",
            "year": 3,
            "start_date": today - timedelta(days=30),
            "end_date": today + timedelta(days=120),
            "start_day_order": 1,
            "total_day_orders": 5,
            "is_active": True,
            "created_at": datetime.utcnow()
        }
    ]
    spell_ids = db[COLLECTIONS["spells"]].insert_many(spells).inserted_ids
    print(f"✓ Created {len(spells)} sample spells")
    
    # 4. Create Sample Timetables (CSE Year 3 Spell 5)
    cse_spell_id = spell_ids[0]
    
    timetable_data = [
        {
            "spell_id": str(cse_spell_id),
            "department": "CSE",
            "year": 3,
            "day_order": 1,
            "periods": [
                {"period": 1, "subject": "Compiler Design", "subject_code": "CS501", "faculty": "Dr. Ramesh"},
                {"period": 2, "subject": "Database Management Systems", "subject_code": "CS502", "faculty": "Dr. Lakshmi"},
                {"period": 3, "subject": "Computer Networks", "subject_code": "CS503", "faculty": "Dr. Kumar"},
                {"period": 4, "subject": "Operating Systems", "subject_code": "CS504", "faculty": "Dr. Priya"},
                {"period": 5, "subject": "BREAK", "subject_code": "", "faculty": ""},
                {"period": 6, "subject": "Software Engineering", "subject_code": "CS505", "faculty": "Dr. Suresh"},
                {"period": 7, "subject": "Web Technologies", "subject_code": "CS506", "faculty": "Dr. Meena"},
                {"period": 8, "subject": "CN Lab", "subject_code": "CS503L", "faculty": "Dr. Kumar"}
            ],
            "created_at": datetime.utcnow()
        },
        {
            "spell_id": str(cse_spell_id),
            "department": "CSE",
            "year": 3,
            "day_order": 2,
            "periods": [
                {"period": 1, "subject": "Database Management Systems", "subject_code": "CS502", "faculty": "Dr. Lakshmi"},
                {"period": 2, "subject": "Operating Systems", "subject_code": "CS504", "faculty": "Dr. Priya"},
                {"period": 3, "subject": "Compiler Design", "subject_code": "CS501", "faculty": "Dr. Ramesh"},
                {"period": 4, "subject": "Web Technologies", "subject_code": "CS506", "faculty": "Dr. Meena"},
                {"period": 5, "subject": "BREAK", "subject_code": "", "faculty": ""},
                {"period": 6, "subject": "Computer Networks", "subject_code": "CS503", "faculty": "Dr. Kumar"},
                {"period": 7, "subject": "DBMS Lab", "subject_code": "CS502L", "faculty": "Dr. Lakshmi"},
                {"period": 8, "subject": "DBMS Lab", "subject_code": "CS502L", "faculty": "Dr. Lakshmi"}
            ],
            "created_at": datetime.utcnow()
        },
        {
            "spell_id": str(cse_spell_id),
            "department": "CSE",
            "year": 3,
            "day_order": 3,
            "periods": [
                {"period": 1, "subject": "Operating Systems", "subject_code": "CS504", "faculty": "Dr. Priya"},
                {"period": 2, "subject": "Software Engineering", "subject_code": "CS505", "faculty": "Dr. Suresh"},
                {"period": 3, "subject": "Web Technologies", "subject_code": "CS506", "faculty": "Dr. Meena"},
                {"period": 4, "subject": "Database Management Systems", "subject_code": "CS502", "faculty": "Dr. Lakshmi"},
                {"period": 5, "subject": "BREAK", "subject_code": "", "faculty": ""},
                {"period": 6, "subject": "Compiler Design", "subject_code": "CS501", "faculty": "Dr. Ramesh"},
                {"period": 7, "subject": "Computer Networks", "subject_code": "CS503", "faculty": "Dr. Kumar"},
                {"period": 8, "subject": "OS Lab", "subject_code": "CS504L", "faculty": "Dr. Priya"}
            ],
            "created_at": datetime.utcnow()
        },
        {
            "spell_id": str(cse_spell_id),
            "department": "CSE",
            "year": 3,
            "day_order": 4,
            "periods": [
                {"period": 1, "subject": "Computer Networks", "subject_code": "CS503", "faculty": "Dr. Kumar"},
                {"period": 2, "subject": "Compiler Design", "subject_code": "CS501", "faculty": "Dr. Ramesh"},
                {"period": 3, "subject": "Software Engineering", "subject_code": "CS505", "faculty": "Dr. Suresh"},
                {"period": 4, "subject": "Operating Systems", "subject_code": "CS504", "faculty": "Dr. Priya"},
                {"period": 5, "subject": "BREAK", "subject_code": "", "faculty": ""},
                {"period": 6, "subject": "Web Technologies", "subject_code": "CS506", "faculty": "Dr. Meena"},
                {"period": 7, "subject": "CD Lab", "subject_code": "CS501L", "faculty": "Dr. Ramesh"},
                {"period": 8, "subject": "CD Lab", "subject_code": "CS501L", "faculty": "Dr. Ramesh"}
            ],
            "created_at": datetime.utcnow()
        },
        {
            "spell_id": str(cse_spell_id),
            "department": "CSE",
            "year": 3,
            "day_order": 5,
            "periods": [
                {"period": 1, "subject": "Web Technologies", "subject_code": "CS506", "faculty": "Dr. Meena"},
                {"period": 2, "subject": "Computer Networks", "subject_code": "CS503", "faculty": "Dr. Kumar"},
                {"period": 3, "subject": "Operating Systems", "subject_code": "CS504", "faculty": "Dr. Priya"},
                {"period": 4, "subject": "Compiler Design", "subject_code": "CS501", "faculty": "Dr. Ramesh"},
                {"period": 5, "subject": "BREAK", "subject_code": "", "faculty": ""},
                {"period": 6, "subject": "Database Management Systems", "subject_code": "CS502", "faculty": "Dr. Lakshmi"},
                {"period": 7, "subject": "Software Engineering", "subject_code": "CS505", "faculty": "Dr. Suresh"},
                {"period": 8, "subject": "Web Lab", "subject_code": "CS506L", "faculty": "Dr. Meena"}
            ],
            "created_at": datetime.utcnow()
        }
    ]
    db[COLLECTIONS["timetables"]].insert_many(timetable_data)
    print(f"✓ Created {len(timetable_data)} sample timetables for CSE Year 3")
    
    print("✓ Sample data seeding completed!")
    print("\n" + "="*60)
    print("LOGIN CREDENTIALS:")
    print("="*60)
    print("Admin:")
    print("  Username: admin")
    print("  Password: admin123")
    print("\nStudent:")
    print("  Roll Number: 21CS001")
    print("  Password: student123")
    print("="*60)
