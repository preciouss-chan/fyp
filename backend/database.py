from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from config import Config
import os

# MongoDB connection
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
DATABASE_NAME = os.getenv('DATABASE_NAME', 'moodstudy')

db = None
client = None

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    # Test connection
    client.admin.command('ping')
    db = client[DATABASE_NAME]
    print(f"✓ Connected to MongoDB: {DATABASE_NAME}")
except (ConnectionFailure, ServerSelectionTimeoutError) as e:
    print(f"✗ Failed to connect to MongoDB: {e}")
    print(f"  URI: {MONGO_URI}")
    print(f"  Please ensure MongoDB is running: brew services start mongodb-community")
    db = None
    client = None
except Exception as e:
    print(f"✗ Unexpected error connecting to MongoDB: {e}")
    db = None
    client = None

# Collections - with fallback check
if db is None:
    print("WARNING: MongoDB not connected. Database operations will fail.")
    print("Please start MongoDB and restart the Flask server.")
    users_collection = None
    tasks_collection = None
    mood_history_collection = None
else:
    users_collection = db.users
    tasks_collection = db.tasks
    mood_history_collection = db.mood_history

def get_db():
    """Get database instance"""
    return db

def get_collections():
    """Get all collections"""
    return {
        'users': users_collection,
        'tasks': tasks_collection,
        'mood_history': mood_history_collection
    }

