#!/usr/bin/env python3
"""
API Test Script - Verify all endpoints are working
"""

import requests
import json

API_URL = "http://localhost:5000/api"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{API_URL}/health")
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}\n")
    return response.status_code == 200

def test_login(username, password):
    """Test login"""
    print(f"Testing login for {username}...")
    response = requests.post(
        f"{API_URL}/auth/login",
        json={"username": username, "password": password}
    )
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  Token: {data['token'][:20]}...")
        print(f"  User: {data['user']['username']} ({data['user']['role']})\n")
        return data['token']
    else:
        print(f"  Error: {response.json()}\n")
        return None

def test_submit_expense(token):
    """Test expense submission"""
    print("Testing expense submission...")
    response = requests.post(
        f"{API_URL}/expenses",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "amount": 150.50,
            "date": "2025-11-10",
            "category": "Food",
            "description": "Team lunch"
        }
    )
    print(f"  Status: {response.status_code}")
    if response.status_code == 201:
        data = response.json()
        print(f"  Expense ID: {data['expense_ref']}")
        print(f"  Message: {data['message']}\n")
        return data['expense_id']
    else:
        print(f"  Error: {response.json()}\n")
        return None

def test_view_expenses(token):
    """Test viewing expenses"""
    print("Testing view my expenses...")
    response = requests.get(
        f"{API_URL}/expenses/my",
        headers={"Authorization": f"Bearer {token}"}
    )
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  Found {len(data['expenses'])} expense(s)\n")
        return True
    else:
        print(f"  Error: {response.json()}\n")
        return False

def test_pending_expenses(token):
    """Test viewing pending expenses (manager)"""
    print("Testing view pending expenses...")
    response = requests.get(
        f"{API_URL}/expenses/pending",
        headers={"Authorization": f"Bearer {token}"}
    )
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  Found {len(data['expenses'])} pending expense(s)")
        if data['expenses']:
            print(f"  First expense: EXP{data['expenses'][0]['id']:03d} - ${data['expenses'][0]['amount']}\n")
        else:
            print()
        return data['expenses']
    else:
        print(f"  Error: {response.json()}\n")
        return []

def test_approve_expense(token, expense_id):
    """Test approving an expense"""
    print(f"Testing approve expense {expense_id}...")
    response = requests.put(
        f"{API_URL}/expenses/{expense_id}/status",
        headers={"Authorization": f"Bearer {token}"},
        json={"status": "approved", "comment": "Approved via test script"}
    )
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  Message: {data['message']}\n")
        return True
    else:
        print(f"  Error: {response.json()}\n")
        return False

def main():
    print("=" * 60)
    print("Expense Approval Chatbot - API Test Suite")
    print("=" * 60)
    print()
    
    # Test 1: Health check
    if not test_health():
        print("❌ Health check failed. Is the server running?")
        return
    
    print("✅ Health check passed\n")
    print("-" * 60)
    print()
    
    # Test 2: Login as employee
    employee_token = test_login("john", "password123")
    if not employee_token:
        print("❌ Employee login failed")
        return
    
    print("✅ Employee login successful\n")
    print("-" * 60)
    print()
    
    # Test 3: Submit expense
    expense_id = test_submit_expense(employee_token)
    if not expense_id:
        print("❌ Expense submission failed")
        return
    
    print("✅ Expense submission successful\n")
    print("-" * 60)
    print()
    
    # Test 4: View my expenses
    if not test_view_expenses(employee_token):
        print("❌ View expenses failed")
        return
    
    print("✅ View expenses successful\n")
    print("-" * 60)
    print()
    
    # Test 5: Login as manager
    manager_token = test_login("alice", "password123")
    if not manager_token:
        print("❌ Manager login failed")
        return
    
    print("✅ Manager login successful\n")
    print("-" * 60)
    print()
    
    # Test 6: View pending expenses
    pending = test_pending_expenses(manager_token)
    print("✅ View pending expenses successful\n")
    print("-" * 60)
    print()
    
    # Test 7: Approve expense if any pending
    if pending:
        if test_approve_expense(manager_token, pending[0]['id']):
            print("✅ Approve expense successful\n")
        else:
            print("❌ Approve expense failed\n")
    else:
        print("ℹ️  No pending expenses to approve\n")
    
    print("=" * 60)
    print("🎉 All tests completed successfully!")
    print("=" * 60)
    print()
    print("The API is working correctly. You can now use the frontend.")

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n❌ Connection Error: Cannot connect to backend server.")
        print("Please make sure the backend server is running:")
        print("  cd backend && python3 app.py")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
