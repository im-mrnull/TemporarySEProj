"""
Database initialization and management
"""
import sqlite3
from datetime import datetime
import bcrypt

DB_NAME = 'expenses.db'

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with tables and sample data"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            manager_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (manager_id) REFERENCES users(id)
        )
    ''')
    
    # Create expenses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            date DATE NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            receipt_path TEXT,
            status TEXT NOT NULL DEFAULT 'pending',
            manager_comment TEXT,
            approved_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (approved_by) REFERENCES users(id)
        )
    ''')
    
    # Create sessions table for authentication
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    conn.commit()
    
    # Add sample users if database is empty
    cursor.execute('SELECT COUNT(*) FROM users')
    count = cursor.fetchone()[0]
    if count == 0:
        print("Adding sample users...")
        
        # Hash passwords
        password1 = bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt())
        password2 = bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt())
        password3 = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt())
        
        # Insert users
        cursor.execute('''
            INSERT INTO users (username, password_hash, role, manager_id) 
            VALUES (?, ?, ?, ?)
        ''', ('alice', password2, 'manager', None))
        
        cursor.execute('''
            INSERT INTO users (username, password_hash, role, manager_id) 
            VALUES (?, ?, ?, ?)
        ''', ('john', password1, 'employee', 1))
        
        cursor.execute('''
            INSERT INTO users (username, password_hash, role, manager_id) 
            VALUES (?, ?, ?, ?)
        ''', ('admin', password3, 'admin', None))
        
        conn.commit()
        print("Sample users created:")
        print("  - john (employee, password: password123)")
        print("  - alice (manager, password: password123)")
        print("  - admin (admin, password: admin123)")
    
    conn.close()
    print("Database initialized successfully!")

if __name__ == '__main__':
    init_db()
