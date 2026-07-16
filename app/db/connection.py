from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
from app.core.config import settings

# MongoDB client
client = None
db = None


def connect_to_mongo():
    """Connect to MongoDB"""
    global client, db
    try:
        client = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        db = client[settings.DATABASE_NAME]
        print(f"✓ Connected to MongoDB: {settings.DATABASE_NAME}")
        return db
    except ServerSelectionTimeoutError as e:
        message = (
            f"✗ MongoDB connection error: {e}\n"
            f"Please ensure MongoDB is installed and running at {settings.MONGODB_URI}.\n"
            "On Windows, start the MongoDB service or run mongod.exe before launching the app."
        )
        print(message)
        raise ConnectionError(message) from e
    except Exception as e:
        print(f"✗ MongoDB connection error: {e}")
        raise


def close_mongo_connection():
    """Close MongoDB connection"""
    global client
    if client:
        client.close()
        print("✓ MongoDB connection closed")


def get_database():
    """Get database instance"""
    global db
    if db is None:
        connect_to_mongo()
    return db


# Collection names
COLLECTIONS = {
    "admins": "admins",
    "students": "students",
    "spells": "spells",
    "timetables": "timetables",
    "holidays": "holidays",
    "day_order_overrides": "day_order_overrides",
    "notes": "notes",
    "notifications": "notifications"
}
