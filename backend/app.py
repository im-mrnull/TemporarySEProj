"""
Main Flask application for Expense Approval Chatbot
"""
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from database import init_db
import os

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Import routes
from routes.auth import auth_bp
from routes.expenses import expenses_bp

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(expenses_bp, url_prefix='/api/expenses')

@app.route('/')
def index():
    """API root endpoint"""
    return jsonify({
        'message': 'Expense Approval Chatbot API',
        'version': '1.0',
        'endpoints': {
            'auth': '/api/auth',
            'expenses': '/api/expenses'
        }
    })

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize database
    print("Initializing database...")
    init_db()
    
    # Run the app
    print("\n" + "="*50)
    print("🚀 Expense Approval Chatbot API")
    print("="*50)
    print("Server running at: http://localhost:5000")
    print("API endpoints:")
    print("  - POST /api/auth/login")
    print("  - POST /api/auth/logout")
    print("  - GET  /api/auth/me")
    print("  - POST /api/expenses")
    print("  - GET  /api/expenses/my")
    print("  - GET  /api/expenses/pending")
    print("  - PUT  /api/expenses/<id>/status")
    print("\nTest users:")
    print("  - john / password123 (employee)")
    print("  - alice / password123 (manager)")
    print("  - admin / admin123 (admin)")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
