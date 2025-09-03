import sqlite3
import json
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = 'users.db'

def init_db():
    """Initialize the database with required tables"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Drop existing tables to recreate with correct schema
    c.execute("DROP TABLE IF EXISTS user_states")
    c.execute("DROP TABLE IF EXISTS prescriptions")
    c.execute("DROP TABLE IF EXISTS dose_logs")

    # User states table for conversation tracking
    c.execute("""
    CREATE TABLE user_states (
        phone_number TEXT PRIMARY KEY,
        status TEXT,
        data TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # User prescriptions table
    c.execute("""
    CREATE TABLE prescriptions (
        phone_number TEXT PRIMARY KEY,
        prescription_data TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Dose logs table
    c.execute("""
    CREATE TABLE dose_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        phone_number TEXT,
        meal TEXT,
        actual_dose REAL,
        prescribed_dose REAL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()
    logger.info("Database initialized successfully")

def get_user_state(phone_number):
    """Get current user state for conversation tracking"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("SELECT status, data FROM user_states WHERE phone_number = ?", (phone_number,))
    result = c.fetchone()
    conn.close()

    if result:
        status, data = result
        return {'status': status, 'data': json.loads(data) if data else {}}
    return None

def update_user_state(phone_number, status, data):
    """Update user state for conversation tracking"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
    INSERT OR REPLACE INTO user_states (phone_number, status, data, updated_at)
    VALUES (?, ?, ?, ?)
    """, (phone_number, status, json.dumps(data), datetime.now()))

    conn.commit()
    conn.close()

def clear_user_state(phone_number):
    """Clear user state (end conversation)"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("DELETE FROM user_states WHERE phone_number = ?", (phone_number,))

    conn.commit()
    conn.close()

def get_user_prescription(phone_number):
    """Get user's custom prescription"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("SELECT prescription_data FROM prescriptions WHERE phone_number = ?", (phone_number,))
    result = c.fetchone()
    conn.close()

    if result:
        return json.loads(result[0])
    return None

def save_user_prescription(phone_number, prescription):
    """Save user's custom prescription"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
    INSERT OR REPLACE INTO prescriptions (phone_number, prescription_data, created_at)
    VALUES (?, ?, ?)
    """, (phone_number, json.dumps(prescription), datetime.now()))

    conn.commit()
    conn.close()

def log_dose_entry(phone_number, meal, actual_dose, prescribed_dose):
    """Log a dose entry for tracking"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
    INSERT INTO dose_logs (phone_number, meal, actual_dose, prescribed_dose, timestamp)
    VALUES (?, ?, ?, ?, ?)
    """, (phone_number, meal, actual_dose, prescribed_dose, datetime.now()))

    conn.commit()
    conn.close()
