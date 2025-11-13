"""
Data models and helper functions
"""
from database import get_db_connection
import secrets
from datetime import datetime, timedelta

class User:
    @staticmethod
    def get_by_id(user_id):
        """Get user by ID"""
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
        conn.close()
        return user
    
    @staticmethod
    def get_by_username(username):
        """Get user by username"""
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        return user
    
    @staticmethod
    def get_all():
        """Get all users"""
        conn = get_db_connection()
        users = conn.execute('SELECT id, username, role, manager_id FROM users').fetchall()
        conn.close()
        return users

class Session:
    @staticmethod
    def create(user_id):
        """Create a new session token"""
        token = secrets.token_hex(32)
        expires_at = datetime.now() + timedelta(hours=2)
        
        conn = get_db_connection()
        conn.execute(
            'INSERT INTO sessions (user_id, token, expires_at) VALUES (?, ?, ?)',
            (user_id, token, expires_at)
        )
        conn.commit()
        conn.close()
        
        return token
    
    @staticmethod
    def get_user_by_token(token):
        """Get user from session token"""
        conn = get_db_connection()
        session = conn.execute('''
            SELECT s.*, u.* FROM sessions s
            JOIN users u ON s.user_id = u.id
            WHERE s.token = ? AND s.expires_at > datetime('now')
        ''', (token,)).fetchone()
        conn.close()
        return session
    
    @staticmethod
    def delete(token):
        """Delete session (logout)"""
        conn = get_db_connection()
        conn.execute('DELETE FROM sessions WHERE token = ?', (token,))
        conn.commit()
        conn.close()

class Expense:
    @staticmethod
    def create(user_id, amount, date, category, description, receipt_path=None):
        """Create a new expense"""
        conn = get_db_connection()
        cursor = conn.execute('''
            INSERT INTO expenses (user_id, amount, date, category, description, receipt_path, status)
            VALUES (?, ?, ?, ?, ?, ?, 'pending')
        ''', (user_id, amount, date, category, description, receipt_path))
        expense_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return expense_id
    
    @staticmethod
    def get_by_id(expense_id):
        """Get expense by ID"""
        conn = get_db_connection()
        expense = conn.execute('''
            SELECT e.*, u.username as submitter_name, m.username as approver_name
            FROM expenses e
            JOIN users u ON e.user_id = u.id
            LEFT JOIN users m ON e.approved_by = m.id
            WHERE e.id = ?
        ''', (expense_id,)).fetchone()
        conn.close()
        return expense
    
    @staticmethod
    def get_by_user(user_id):
        """Get all expenses for a user"""
        conn = get_db_connection()
        expenses = conn.execute('''
            SELECT e.*, m.username as approver_name
            FROM expenses e
            LEFT JOIN users m ON e.approved_by = m.id
            WHERE e.user_id = ?
            ORDER BY e.created_at DESC
        ''', (user_id,)).fetchall()
        conn.close()
        return expenses
    
    @staticmethod
    def get_pending_for_manager(manager_id):
        """Get pending expenses for a manager's team"""
        conn = get_db_connection()
        expenses = conn.execute('''
            SELECT e.*, u.username as submitter_name
            FROM expenses e
            JOIN users u ON e.user_id = u.id
            WHERE u.manager_id = ? AND e.status = 'pending'
            ORDER BY e.created_at ASC
        ''', (manager_id,)).fetchall()
        conn.close()
        return expenses
    
    @staticmethod
    def get_team_expenses(manager_id):
        """Get all expenses for a manager's team"""
        conn = get_db_connection()
        expenses = conn.execute('''
            SELECT e.*, u.username as submitter_name, m.username as approver_name
            FROM expenses e
            JOIN users u ON e.user_id = u.id
            LEFT JOIN users m ON e.approved_by = m.id
            WHERE u.manager_id = ?
            ORDER BY e.created_at DESC
        ''', (manager_id,)).fetchall()
        conn.close()
        return expenses
    
    @staticmethod
    def update_status(expense_id, status, manager_id, comment=None):
        """Update expense status (approve/reject)"""
        conn = get_db_connection()
        conn.execute('''
            UPDATE expenses 
            SET status = ?, approved_by = ?, manager_comment = ?, updated_at = datetime('now')
            WHERE id = ?
        ''', (status, manager_id, comment, expense_id))
        conn.commit()
        conn.close()
    
    @staticmethod
    def get_all():
        """Get all expenses (admin only)"""
        conn = get_db_connection()
        expenses = conn.execute('''
            SELECT e.*, u.username as submitter_name, m.username as approver_name
            FROM expenses e
            JOIN users u ON e.user_id = u.id
            LEFT JOIN users m ON e.approved_by = m.id
            ORDER BY e.created_at DESC
        ''').fetchall()
        conn.close()
        return expenses
