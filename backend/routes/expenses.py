"""
Expense management routes
"""
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from models import Expense, Session, User

expenses_bp = Blueprint('expenses', __name__)

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_current_user(request):
    """Get current user from token"""
    token = request.headers.get('Authorization')
    if not token or not token.startswith('Bearer '):
        return None
    
    token = token[7:]
    return Session.get_user_by_token(token)

@expenses_bp.route('/', methods=['POST'])
def create_expense():
    """Create a new expense"""
    try:
        user = get_current_user(request)
        if not user:
            return jsonify({'error': 'Unauthorized'}), 401
        
        data = request.json
        amount = data.get('amount')
        date = data.get('date')
        category = data.get('category')
        description = data.get('description')
        
        # Validate required fields
        if not amount or not date or not category:
            return jsonify({'error': 'Amount, date, and category are required'}), 400
        
        # Validate amount
        try:
            amount = float(amount)
            if amount <= 0:
                return jsonify({'error': 'Amount must be greater than 0'}), 400
        except ValueError:
            return jsonify({'error': 'Invalid amount'}), 400
        
        # Validate category
        valid_categories = ['Travel', 'Food', 'Office', 'Other']
        if category not in valid_categories:
            return jsonify({'error': f'Category must be one of: {", ".join(valid_categories)}'}), 400
        
        # Validate date format
        try:
            datetime.strptime(date, '%Y-%m-%d')
        except ValueError:
            return jsonify({'error': 'Date must be in YYYY-MM-DD format'}), 400
        
        # Create expense
        expense_id = Expense.create(user['id'], amount, date, category, description)
        
        return jsonify({
            'message': 'Expense submitted successfully',
            'expense_id': expense_id,
            'expense_ref': f'EXP{expense_id:03d}'
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@expenses_bp.route('/upload', methods=['POST'])
def upload_receipt():
    """Upload receipt for an expense"""
    try:
        user = get_current_user(request)
        if not user:
            return jsonify({'error': 'Unauthorized'}), 401
        
        expense_id = request.form.get('expense_id')
        if not expense_id:
            return jsonify({'error': 'Expense ID required'}), 400
        
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file
        if not allowed_file(file.filename):
            return jsonify({'error': 'Only images (png, jpg, jpeg) and PDF files are allowed'}), 400
        
        # Get expense and verify ownership
        expense = Expense.get_by_id(expense_id)
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404
        
        if expense['user_id'] != user['id']:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Save file
        filename = secure_filename(f"expense_{expense_id}_{file.filename}")
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Update expense with receipt path
        from database import get_db_connection
        conn = get_db_connection()
        conn.execute(
            'UPDATE expenses SET receipt_path = ? WHERE id = ?',
            (filepath, expense_id)
        )
        conn.commit()
        conn.close()
        
        return jsonify({
            'message': 'Receipt uploaded successfully',
            'file_path': filepath
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@expenses_bp.route('/my', methods=['GET'])
def get_my_expenses():
    """Get current user's expenses"""
    try:
        user = get_current_user(request)
        if not user:
            return jsonify({'error': 'Unauthorized'}), 401
        
        expenses = Expense.get_by_user(user['id'])
        
        return jsonify({
            'expenses': [dict(expense) for expense in expenses]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@expenses_bp.route('/<int:expense_id>', methods=['GET'])
def get_expense(expense_id):
    """Get expense details"""
    try:
        user = get_current_user(request)
        if not user:
            return jsonify({'error': 'Unauthorized'}), 401
        
        expense = Expense.get_by_id(expense_id)
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404
        
        # Check permissions
        if user['role'] == 'employee' and expense['user_id'] != user['id']:
            return jsonify({'error': 'Unauthorized'}), 403
        
        if user['role'] == 'manager':
            # Check if expense belongs to team member
            submitter = User.get_by_id(expense['user_id'])
            if submitter['manager_id'] != user['id'] and expense['user_id'] != user['id']:
                return jsonify({'error': 'Unauthorized'}), 403
        
        return jsonify({'expense': dict(expense)}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@expenses_bp.route('/pending', methods=['GET'])
def get_pending_expenses():
    """Get pending expenses for manager"""
    try:
        user = get_current_user(request)
        if not user:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if user['role'] not in ['manager', 'admin']:
            return jsonify({'error': 'Only managers can view pending expenses'}), 403
        
        expenses = Expense.get_pending_for_manager(user['id'])
        
        return jsonify({
            'expenses': [dict(expense) for expense in expenses]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@expenses_bp.route('/team', methods=['GET'])
def get_team_expenses():
    """Get all team expenses for manager"""
    try:
        user = get_current_user(request)
        if not user:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if user['role'] not in ['manager', 'admin']:
            return jsonify({'error': 'Only managers can view team expenses'}), 403
        
        if user['role'] == 'admin':
            expenses = Expense.get_all()
        else:
            expenses = Expense.get_team_expenses(user['id'])
        
        return jsonify({
            'expenses': [dict(expense) for expense in expenses]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@expenses_bp.route('/<int:expense_id>/status', methods=['PUT'])
def update_expense_status(expense_id):
    """Update expense status (approve/reject)"""
    try:
        user = get_current_user(request)
        if not user:
            return jsonify({'error': 'Unauthorized'}), 401
        
        if user['role'] not in ['manager', 'admin']:
            return jsonify({'error': 'Only managers can update expense status'}), 403
        
        data = request.json
        status = data.get('status')
        comment = data.get('comment', '')
        
        if status not in ['approved', 'rejected']:
            return jsonify({'error': 'Status must be "approved" or "rejected"'}), 400
        
        # Get expense
        expense = Expense.get_by_id(expense_id)
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404
        
        # Check if manager can approve this expense
        if user['role'] == 'manager':
            submitter = User.get_by_id(expense['user_id'])
            if submitter['manager_id'] != user['id']:
                return jsonify({'error': 'You can only approve expenses from your team'}), 403
        
        # Update status
        Expense.update_status(expense_id, status, user['id'], comment)
        
        return jsonify({
            'message': f'Expense {status} successfully',
            'expense_id': expense_id
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
