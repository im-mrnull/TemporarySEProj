# Simple Expense Approval Chatbot - Implementation Plan

## Project Overview
A web-based conversational chatbot for expense submission and approval with basic authentication and workflow management.

---

## Simplified Scope

### **What We'll Implement (Priority Features)**
1. ✅ Basic user authentication (username/password)
2. ✅ Simple chat interface for expense submission
3. ✅ Expense storage in database
4. ✅ Basic approval workflow (manager approve/reject)
5. ✅ View expense status
6. ✅ Simple file upload for receipts

### **What We'll Skip/Simplify**
- ❌ Email notifications (can be console logs instead)
- ❌ Advanced reporting and CSV export
- ❌ HTTPS (use HTTP for development)
- ❌ Complex session management (simple token-based)
- ❌ Mobile responsiveness (focus on desktop first)
- ❌ Advanced validation rules

---

## Technology Stack (Recommended)

### **Backend**
- **Language**: Python (Flask) or Node.js (Express)
- **Database**: SQLite (simplest, no setup required)
- **API**: REST with JSON

### **Frontend**
- **Framework**: Plain HTML/CSS/JavaScript or React (basic)
- **UI**: Simple chat-like interface with message bubbles

### **Development Tools**
- Git for version control
- Postman for API testing
- VS Code as IDE

---

## Architecture

```
┌─────────────────┐
│   Frontend      │
│  (Chat UI)      │
└────────┬────────┘
         │ HTTP/REST
┌────────▼────────┐
│   Backend API   │
│  (Flask/Express)│
└────────┬────────┘
         │
┌────────▼────────┐
│  SQLite DB      │
│  (expenses.db)  │
└─────────────────┘
```

---

## Database Schema (Simplified)

### **Table: users**
```sql
id              INTEGER PRIMARY KEY AUTOINCREMENT
username        TEXT UNIQUE NOT NULL
password_hash   TEXT NOT NULL
role            TEXT NOT NULL  -- 'employee', 'manager', 'admin'
manager_id      INTEGER        -- FK to users.id
created_at      TIMESTAMP
```

### **Table: expenses**
```sql
id              INTEGER PRIMARY KEY AUTOINCREMENT
user_id         INTEGER NOT NULL  -- FK to users.id
amount          REAL NOT NULL
date            DATE NOT NULL
category        TEXT NOT NULL  -- 'Travel', 'Food', 'Office', 'Other'
description     TEXT
receipt_path    TEXT           -- file path to uploaded receipt
status          TEXT NOT NULL  -- 'pending', 'approved', 'rejected'
manager_comment TEXT
approved_by     INTEGER        -- FK to users.id
created_at      TIMESTAMP
updated_at      TIMESTAMP
```

---

## Implementation Phases

### **Phase 1: Project Setup (Day 1)**
**Goal**: Set up development environment and basic project structure

**Tasks**:
1. Create project directory structure
   ```
   EAchatbot/
   ├── backend/
   │   ├── app.py (or server.js)
   │   ├── models.py
   │   ├── routes/
   │   │   ├── auth.py
   │   │   ├── expenses.py
   │   ├── database.py
   │   └── uploads/
   ├── frontend/
   │   ├── index.html
   │   ├── chat.html
   │   ├── css/
   │   │   └── style.css
   │   └── js/
   │       └── chat.js
   ├── requirements.txt (or package.json)
   └── README.md
   ```

2. Install dependencies
3. Initialize Git repository
4. Create SQLite database

**Deliverables**: Working project structure, empty database

---

### **Phase 2: Authentication System (Day 2-3)**
**Goal**: Implement basic user login/logout

**Requirements Covered**: CHAT-F-001, CHAT-F-002, CHAT-F-003

**Tasks**:
1. Create user registration endpoint (for testing)
2. Implement login API endpoint
   - Accept username/password
   - Validate credentials
   - Return simple auth token
3. Implement logout endpoint
4. Create simple login page
5. Add password hashing (bcrypt)
6. Test with 3 users: 1 employee, 1 manager, 1 admin

**API Endpoints**:
- `POST /api/register` - Create user (testing only)
- `POST /api/login` - Authenticate user
- `POST /api/logout` - End session

**Test Cases**: TC-Auth-01, TC-Auth-02, TC-Auth-03

---

### **Phase 3: Chat Interface (Day 4-5)**
**Goal**: Create basic chat UI and backend

**Tasks**:
1. Design chat interface HTML/CSS
   - Message input box
   - Message display area
   - File upload button
2. Implement chat message handling
3. Create bot response logic for:
   - Greetings
   - Help commands
   - Expense submission prompts
4. Add simple command parser
   - "submit expense"
   - "view expenses"
   - "help"

**Deliverables**: Working chat interface with basic interactions

---

### **Phase 4: Expense Submission (Day 6-8)**
**Goal**: Allow users to submit expenses through chat

**Requirements Covered**: CHAT-F-010, CHAT-F-011, CHAT-F-012, CHAT-F-013, CHAT-F-014

**Tasks**:
1. Implement expense submission API
   - `POST /api/expenses` - Create new expense
2. Add form validation
   - Amount > 0
   - Required fields check
   - Date format validation
3. Implement file upload
   - Accept image files only (jpg, png, pdf)
   - Store in uploads/ directory
   - Validate file size (< 5MB)
4. Generate unique expense IDs
5. Create chat flow for expense submission:
   ```
   User: "I want to submit an expense"
   Bot:  "Sure! What's the amount?"
   User: "500"
   Bot:  "What category? (Travel/Food/Office/Other)"
   User: "Travel"
   Bot:  "What's the date? (YYYY-MM-DD)"
   User: "2025-11-10"
   Bot:  "Add a description:"
   User: "Taxi to airport"
   Bot:  "Upload receipt (optional):"
   [User uploads file]
   Bot:  "Expense #EXP001 submitted successfully!"
   ```

**API Endpoints**:
- `POST /api/expenses` - Submit expense
- `POST /api/expenses/upload` - Upload receipt

**Test Cases**: TC-Submit-01, TC-Upload-01, TC-Valid-01, TC-ID-01, TC-Cat-01

---

### **Phase 5: Approval Workflow (Day 9-11)**
**Goal**: Allow managers to approve/reject expenses

**Requirements Covered**: CHAT-F-020, CHAT-F-021, CHAT-F-023

**Tasks**:
1. Implement expense routing logic
   - Get user's manager from database
   - Set initial status to 'pending'
2. Create manager dashboard/commands
   - "view pending expenses"
   - "approve expense #ID"
   - "reject expense #ID [reason]"
3. Implement approval/rejection API
   - `PUT /api/expenses/:id/approve` - Approve expense
   - `PUT /api/expenses/:id/reject` - Reject expense
4. Add manager comment field
5. Update expense status in database
6. Show confirmation messages

**Chat Flow Example**:
```
Manager: "show pending expenses"
Bot:     "Pending expenses:
         #EXP001 - John Doe - $500 - Travel
         #EXP002 - Jane Smith - $50 - Food"
Manager: "approve EXP001"
Bot:     "Expense #EXP001 approved!"
Manager: "reject EXP002 No receipt provided"
Bot:     "Expense #EXP002 rejected."
```

**API Endpoints**:
- `GET /api/expenses/pending` - Get pending expenses for manager
- `PUT /api/expenses/:id/status` - Update expense status

**Test Cases**: TC-Route-01, TC-Approve-01, TC-Status-01

---

### **Phase 6: Expense Tracking (Day 12-13)**
**Goal**: Allow users to view their expense history

**Requirements Covered**: CHAT-F-030, CHAT-F-031, CHAT-F-032

**Tasks**:
1. Implement expense query API
   - `GET /api/expenses/my` - Get user's expenses
   - `GET /api/expenses/:id` - Get single expense details
   - `GET /api/expenses/team` - Get team expenses (manager only)
2. Add chat commands
   - "view my expenses"
   - "status of expense #ID"
   - "show team expenses" (manager)
3. Display expense details including:
   - ID, amount, category, date
   - Status (pending/approved/rejected)
   - Manager comments
4. Format output nicely in chat

**Chat Flow**:
```
User: "view my expenses"
Bot:  "Your expenses:
       #EXP001 - $500 - Travel - APPROVED
       #EXP003 - $75 - Food - PENDING
       #EXP004 - $200 - Office - REJECTED (No receipt)"
```

**Test Cases**: TC-View-01, TC-Display-01, TC-Team-01

---

### **Phase 7: Testing & Bug Fixes (Day 14-15)**
**Goal**: Test all features and fix issues

**Tasks**:
1. Manual testing of all user flows
2. Test with different roles (employee, manager, admin)
3. Test edge cases:
   - Invalid inputs
   - Missing data
   - File upload errors
   - Unauthorized access
4. Fix bugs
5. Improve error messages
6. Add input sanitization

**Test Scenarios**:
- Employee submits expense → Manager approves → Employee views status
- Employee submits expense → Manager rejects → Employee views rejection reason
- Manager views only their team's expenses
- Invalid login attempts
- Malformed expense data

---

### **Phase 8: Documentation (Day 16)**
**Goal**: Document the system

**Tasks**:
1. Write README with:
   - Setup instructions
   - How to run the project
   - Default test users
   - API documentation
2. Add code comments
3. Create simple user guide
4. Document known limitations

---

## API Endpoints Summary

### **Authentication**
- `POST /api/register` - Register new user
- `POST /api/login` - Login
- `POST /api/logout` - Logout

### **Expenses**
- `POST /api/expenses` - Submit expense
- `POST /api/expenses/upload` - Upload receipt
- `GET /api/expenses/my` - Get user's expenses
- `GET /api/expenses/pending` - Get pending expenses (manager)
- `GET /api/expenses/team` - Get team expenses (manager)
- `GET /api/expenses/:id` - Get expense details
- `PUT /api/expenses/:id/status` - Update expense status

---

## Chat Commands

### **All Users**
- `help` - Show available commands
- `submit expense` - Start expense submission
- `view my expenses` - Show user's expenses
- `status of expense #ID` - Check specific expense status
- `logout` - End session

### **Manager Only**
- `view pending expenses` - Show pending approvals
- `show team expenses` - View all team expenses
- `approve expense #ID` - Approve expense
- `reject expense #ID [reason]` - Reject expense

---

## Testing Checklist

### **Functional Tests**
- [ ] User can register and login
- [ ] User can submit expense with all fields
- [ ] User can upload receipt image
- [ ] System validates expense data
- [ ] Expense gets unique ID
- [ ] Manager can view pending expenses
- [ ] Manager can approve expense
- [ ] Manager can reject expense with comment
- [ ] User can view their expense history
- [ ] User can see expense status and comments
- [ ] Manager can view team expenses only
- [ ] Unauthorized users cannot access protected routes

### **Security Tests**
- [ ] Passwords are hashed in database
- [ ] Users cannot access other users' expenses
- [ ] Managers can only approve their team's expenses
- [ ] File uploads restricted to images
- [ ] SQL injection protection works
- [ ] Session tokens expire properly

---

## Sample Test Data

### **Users**
```sql
INSERT INTO users VALUES 
(1, 'john', 'hashed_password', 'employee', 2, datetime('now')),
(2, 'alice', 'hashed_password', 'manager', NULL, datetime('now')),
(3, 'admin', 'hashed_password', 'admin', NULL, datetime('now'));
```

### **Expenses**
```sql
INSERT INTO expenses VALUES 
(1, 1, 500.00, '2025-11-10', 'Travel', 'Taxi to airport', 
 '/uploads/receipt1.jpg', 'pending', NULL, NULL, 
 datetime('now'), datetime('now')),
(2, 1, 75.00, '2025-11-09', 'Food', 'Team lunch', 
 NULL, 'approved', 'Approved', 2, 
 datetime('now'), datetime('now'));
```

---

## Quick Start Guide (After Implementation)

### **Setup**
```bash
# Clone repository
cd EAchatbot

# Install dependencies (Python example)
cd backend
pip install flask flask-cors bcrypt
python app.py

# Open frontend
cd ../frontend
# Open index.html in browser or use live server
```

### **Test Accounts**
- **Employee**: john / password123
- **Manager**: alice / password123
- **Admin**: admin / admin123

---

## Success Criteria

**Minimum Viable Product (MVP)**:
1. ✅ Users can login
2. ✅ Employees can submit expenses via chat
3. ✅ Managers can approve/reject expenses
4. ✅ Users can view expense status
5. ✅ Basic file upload works
6. ✅ Data persists in database
7. ✅ Role-based access control works

**Nice to Have** (if time permits):
- Email notifications (or console logs)
- Basic statistics/summary
- Better UI design
- Search functionality
- Date range filters

---

## Estimated Timeline

| Phase | Duration | Tasks |
|-------|----------|-------|
| Phase 1: Setup | 1 day | Project structure, dependencies |
| Phase 2: Auth | 2 days | Login, logout, user management |
| Phase 3: Chat UI | 2 days | Interface, bot logic |
| Phase 4: Expense Submit | 3 days | Forms, validation, file upload |
| Phase 5: Approval | 3 days | Manager workflow, status updates |
| Phase 6: Tracking | 2 days | View expenses, history |
| Phase 7: Testing | 2 days | Bug fixes, edge cases |
| Phase 8: Docs | 1 day | README, comments |
| **Total** | **16 days** | Full implementation |

---

## Risk Mitigation

### **Potential Issues & Solutions**
1. **File upload complexity** → Use simple file system storage, validate file types
2. **Chat interface too complex** → Start with basic form, add chat layer later
3. **Database design issues** → Keep schema simple, use SQLite for easy debugging
4. **Time constraints** → Focus on core features first, skip nice-to-haves
5. **Authentication complexity** → Use simple token-based auth, skip JWT for now

---

## Next Steps

1. **Review this plan** with team/instructor
2. **Choose technology stack** (Python Flask recommended for simplicity)
3. **Set up development environment**
4. **Create GitHub repository**
5. **Start Phase 1** - Project setup
6. **Daily standups** to track progress
7. **Iterate and adjust** plan as needed

---

## Notes

- Keep it simple! Don't over-engineer
- Focus on working features over perfect code
- Test frequently as you build
- Commit changes regularly to Git
- Ask for help when stuck
- Document as you go

---

**Good luck with the implementation! 🚀**
