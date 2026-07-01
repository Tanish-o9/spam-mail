import os
import psycopg2
import pymongo
import redis
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(os.path.join(BASE_DIR, '.env'))

# PostgreSQL settings
DB_NAME = os.getenv('DB_NAME', 'eco_db')
DB_USER = os.getenv('DB_USER', 'eco_user')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'eco_password')
DB_HOST = os.getenv('DB_HOST', '127.0.0.1')
DB_PORT = os.getenv('DB_PORT', '5432')

# MongoDB settings
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'eco_mongo_db')

# Redis settings
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

# Gemini API Key
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# Database connection helpers
def get_postgres_connection():
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT
        )
        return conn
    except Exception as e:
        print(f"[FastAPI DB Error] PostgreSQL Connection failed: {e}")
        return None

def get_mongodb():
    try:
        client = pymongo.MongoClient(MONGO_URI)
        return client[MONGO_DB_NAME]
    except Exception as e:
        print(f"[FastAPI DB Error] MongoDB Connection failed: {e}")
        return None

def get_redis():
    try:
        return redis.Redis.from_url(REDIS_URL, decode_responses=True)
    except Exception as e:
        print(f"[FastAPI Redis Error] Redis Connection failed: {e}")
        return None
