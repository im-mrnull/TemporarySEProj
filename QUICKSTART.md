# Quick Start Guide - Expense Approval Chatbot

## Installation

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Initialize Database
```bash
python3 database.py
```

## Running the Application

### Start Backend Server
```bash
cd backend
python3 app.py
```

Server will start at: `http://localhost:5000`

### Open Frontend
Open in your browser:
```
/home/piripiri/Academics/SE/Project/EAchatbot/index.html
```

Or use a local server:
```bash
cd frontend
python3 -m http.server 8000
```
Then visit: `http://localhost:8000`

## Test Accounts

| Username | Password    | Role     |
|----------|-------------|----------|
| john     | password123 | Employee |
| alice    | password123 | Manager  |
| admin    | admin123    | Admin    |

## Using the Chatbot

### Employee Commands
- `submit expense` - Submit new expense
- `view my expenses` - View your expenses
- `status EXP001` - Check expense status
- `help` - Show all commands

### Manager Commands
- `view pending` - See pending approvals
- `view team` - View team expenses
- `approve EXP001` - Approve expense
- `reject EXP001 [reason]` - Reject expense

## Testing

Run API tests:
```bash
python3 test_api.py
```

## Troubleshooting

**Backend won't start:**
- Verify Python 3.7+ installed
- Run: `pip install -r requirements.txt`

**Can't connect to backend:**
- Ensure backend is running on port 5000
- Check: `curl http://localhost:5000/api/health`

**Database errors:**
- Delete `backend/expenses.db`
- Run: `python3 database.py` again
