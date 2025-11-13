// Chat application JavaScript
const API_URL = 'http://localhost:5000/api';
let token = localStorage.getItem('token');
let user = JSON.parse(localStorage.getItem('user') || '{}');
let conversationState = null;
let expenseData = {};

// Check authentication
if (!token || !user.username) {
    window.location.href = 'index.html';
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    displayUserInfo();
    showWelcomeMessage();
    
    // Event listeners
    document.getElementById('sendBtn').addEventListener('click', sendMessage);
    document.getElementById('chatInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });
    document.getElementById('logoutBtn').addEventListener('click', logout);
    document.getElementById('cancelUploadBtn').addEventListener('click', closeUploadModal);
    document.getElementById('uploadBtn').addEventListener('click', uploadFile);
});

function displayUserInfo() {
    const userInfo = document.getElementById('userInfo');
    userInfo.textContent = `${user.username} (${user.role})`;
}

function showWelcomeMessage() {
    const welcomeMsg = `Hello ${user.username}! 👋\n\nI'm your expense approval assistant. Here are the commands I understand:\n\n` +
        `📝 **submit expense** - Submit a new expense\n` +
        `📋 **view my expenses** - See your submitted expenses\n` +
        `🔍 **status EXP001** - Check status of a specific expense\n` +
        (user.role === 'manager' || user.role === 'admin' ? 
            `⏳ **view pending** - See pending approvals\n` +
            `👥 **view team** - See all team expenses\n` +
            `✅ **approve EXP001** - Approve an expense\n` +
            `❌ **reject EXP001 [reason]** - Reject an expense\n` : '') +
        `❓ **help** - Show this message again\n\n` +
        `Type a command to get started!`;
    
    addBotMessage(welcomeMsg);
}

function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    addUserMessage(message);
    input.value = '';
    
    // Process command
    processCommand(message.toLowerCase());
}

function processCommand(command) {
    // Handle conversation state
    if (conversationState) {
        handleConversationState(command);
        return;
    }
    
    // Parse commands
    if (command === 'help') {
        showWelcomeMessage();
    } else if (command === 'submit expense' || command.includes('submit')) {
        startExpenseSubmission();
    } else if (command === 'view my expenses' || command.includes('my expenses')) {
        viewMyExpenses();
    } else if (command.startsWith('status exp')) {
        const expenseId = command.match(/exp(\d+)/i)?.[1];
        if (expenseId) {
            checkExpenseStatus(expenseId);
        } else {
            addBotMessage('Please specify an expense ID, e.g., "status EXP001"');
        }
    } else if (command === 'view pending' || command.includes('pending')) {
        if (user.role === 'manager' || user.role === 'admin') {
            viewPendingExpenses();
        } else {
            addBotMessage('Sorry, only managers can view pending expenses.');
        }
    } else if (command === 'view team' || command.includes('team')) {
        if (user.role === 'manager' || user.role === 'admin') {
            viewTeamExpenses();
        } else {
            addBotMessage('Sorry, only managers can view team expenses.');
        }
    } else if (command.startsWith('approve exp')) {
        if (user.role === 'manager' || user.role === 'admin') {
            const expenseId = command.match(/exp(\d+)/i)?.[1];
            if (expenseId) {
                approveExpense(expenseId);
            } else {
                addBotMessage('Please specify an expense ID, e.g., "approve EXP001"');
            }
        } else {
            addBotMessage('Sorry, only managers can approve expenses.');
        }
    } else if (command.startsWith('reject exp')) {
        if (user.role === 'manager' || user.role === 'admin') {
            const match = command.match(/reject exp(\d+)\s*(.*)/i);
            if (match) {
                const expenseId = match[1];
                const reason = match[2] || 'No reason provided';
                rejectExpense(expenseId, reason);
            } else {
                addBotMessage('Please specify an expense ID, e.g., "reject EXP001 [reason]"');
            }
        } else {
            addBotMessage('Sorry, only managers can reject expenses.');
        }
    } else {
        addBotMessage(`I didn't understand that command. Type **help** to see available commands.`);
    }
}

function handleConversationState(input) {
    switch (conversationState) {
        case 'amount':
            const amount = parseFloat(input);
            if (isNaN(amount) || amount <= 0) {
                addBotMessage('Please enter a valid amount greater than 0.');
                return;
            }
            expenseData.amount = amount;
            addBotMessage('What category is this expense?\n\n- Travel\n- Food\n- Office\n- Other');
            conversationState = 'category';
            break;
            
        case 'category':
            const categories = ['travel', 'food', 'office', 'other'];
            const category = input.toLowerCase();
            if (!categories.includes(category)) {
                addBotMessage('Please choose one of: Travel, Food, Office, or Other');
                return;
            }
            expenseData.category = category.charAt(0).toUpperCase() + category.slice(1);
            addBotMessage('What\'s the date of the expense? (YYYY-MM-DD format)');
            conversationState = 'date';
            break;
            
        case 'date':
            const dateRegex = /^\d{4}-\d{2}-\d{2}$/;
            if (!dateRegex.test(input)) {
                addBotMessage('Please enter date in YYYY-MM-DD format (e.g., 2025-11-10)');
                return;
            }
            expenseData.date = input;
            addBotMessage('Add a brief description of the expense:');
            conversationState = 'description';
            break;
            
        case 'description':
            expenseData.description = input;
            submitExpense();
            break;
    }
}

function startExpenseSubmission() {
    conversationState = 'amount';
    expenseData = {};
    addBotMessage('Great! Let\'s submit a new expense. 💰\n\nWhat\'s the amount?');
}

async function submitExpense() {
    conversationState = null;
    
    try {
        const response = await fetch(`${API_URL}/expenses`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(expenseData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            addBotMessage(`✅ Expense submitted successfully!\n\n` +
                `**Expense ID:** ${data.expense_ref}\n` +
                `**Amount:** $${expenseData.amount}\n` +
                `**Category:** ${expenseData.category}\n` +
                `**Status:** Pending approval\n\n` +
                `Would you like to upload a receipt? Type **upload ${data.expense_ref}** or continue with other commands.`);
            expenseData = {};
        } else {
            addBotMessage(`❌ Error: ${data.error}`);
        }
    } catch (error) {
        addBotMessage('❌ Connection error. Please check if the server is running.');
        console.error('Error:', error);
    }
}

async function viewMyExpenses() {
    try {
        const response = await fetch(`${API_URL}/expenses/my`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok && data.expenses.length > 0) {
            let message = '📋 **Your Expenses:**\n\n';
            data.expenses.forEach(exp => {
                const status = exp.status.toUpperCase();
                const statusClass = exp.status === 'approved' ? '✅' : 
                                  exp.status === 'rejected' ? '❌' : '⏳';
                message += `${statusClass} **EXP${String(exp.id).padStart(3, '0')}** - $${exp.amount}\n`;
                message += `   Category: ${exp.category} | Date: ${exp.date}\n`;
                message += `   Status: ${status}\n`;
                if (exp.manager_comment) {
                    message += `   Comment: ${exp.manager_comment}\n`;
                }
                message += '\n';
            });
            addBotMessage(message);
        } else if (response.ok) {
            addBotMessage('You haven\'t submitted any expenses yet. Type **submit expense** to create one!');
        } else {
            addBotMessage(`❌ Error: ${data.error}`);
        }
    } catch (error) {
        addBotMessage('❌ Connection error.');
        console.error('Error:', error);
    }
}

async function checkExpenseStatus(expenseId) {
    try {
        const response = await fetch(`${API_URL}/expenses/${expenseId}`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            const exp = data.expense;
            const statusIcon = exp.status === 'approved' ? '✅' : 
                             exp.status === 'rejected' ? '❌' : '⏳';
            let message = `${statusIcon} **Expense Details - EXP${String(exp.id).padStart(3, '0')}**\n\n`;
            message += `**Amount:** $${exp.amount}\n`;
            message += `**Category:** ${exp.category}\n`;
            message += `**Date:** ${exp.date}\n`;
            message += `**Description:** ${exp.description || 'N/A'}\n`;
            message += `**Status:** ${exp.status.toUpperCase()}\n`;
            message += `**Submitted by:** ${exp.submitter_name}\n`;
            if (exp.approver_name) {
                message += `**Reviewed by:** ${exp.approver_name}\n`;
            }
            if (exp.manager_comment) {
                message += `**Manager comment:** ${exp.manager_comment}\n`;
            }
            addBotMessage(message);
        } else {
            addBotMessage(`❌ Error: ${data.error}`);
        }
    } catch (error) {
        addBotMessage('❌ Connection error.');
        console.error('Error:', error);
    }
}

async function viewPendingExpenses() {
    try {
        const response = await fetch(`${API_URL}/expenses/pending`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok && data.expenses.length > 0) {
            let message = '⏳ **Pending Approvals:**\n\n';
            data.expenses.forEach(exp => {
                message += `**EXP${String(exp.id).padStart(3, '0')}** - ${exp.submitter_name}\n`;
                message += `   Amount: $${exp.amount} | Category: ${exp.category}\n`;
                message += `   Date: ${exp.date}\n`;
                message += `   Description: ${exp.description || 'N/A'}\n\n`;
            });
            message += 'Type **approve EXP###** or **reject EXP### [reason]** to process.';
            addBotMessage(message);
        } else if (response.ok) {
            addBotMessage('No pending expenses to review! 🎉');
        } else {
            addBotMessage(`❌ Error: ${data.error}`);
        }
    } catch (error) {
        addBotMessage('❌ Connection error.');
        console.error('Error:', error);
    }
}

async function viewTeamExpenses() {
    try {
        const response = await fetch(`${API_URL}/expenses/team`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok && data.expenses.length > 0) {
            let message = '👥 **Team Expenses:**\n\n';
            data.expenses.forEach(exp => {
                const statusIcon = exp.status === 'approved' ? '✅' : 
                                 exp.status === 'rejected' ? '❌' : '⏳';
                message += `${statusIcon} **EXP${String(exp.id).padStart(3, '0')}** - ${exp.submitter_name}\n`;
                message += `   Amount: $${exp.amount} | Status: ${exp.status.toUpperCase()}\n`;
                message += `   Category: ${exp.category} | Date: ${exp.date}\n\n`;
            });
            addBotMessage(message);
        } else if (response.ok) {
            addBotMessage('No team expenses found.');
        } else {
            addBotMessage(`❌ Error: ${data.error}`);
        }
    } catch (error) {
        addBotMessage('❌ Connection error.');
        console.error('Error:', error);
    }
}

async function approveExpense(expenseId) {
    try {
        const response = await fetch(`${API_URL}/expenses/${expenseId}/status`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ status: 'approved', comment: 'Approved' })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            addBotMessage(`✅ Expense EXP${String(expenseId).padStart(3, '0')} has been approved!`);
        } else {
            addBotMessage(`❌ Error: ${data.error}`);
        }
    } catch (error) {
        addBotMessage('❌ Connection error.');
        console.error('Error:', error);
    }
}

async function rejectExpense(expenseId, reason) {
    try {
        const response = await fetch(`${API_URL}/expenses/${expenseId}/status`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ status: 'rejected', comment: reason })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            addBotMessage(`❌ Expense EXP${String(expenseId).padStart(3, '0')} has been rejected.\nReason: ${reason}`);
        } else {
            addBotMessage(`❌ Error: ${data.error}`);
        }
    } catch (error) {
        addBotMessage('❌ Connection error.');
        console.error('Error:', error);
    }
}

async function logout() {
    try {
        await fetch(`${API_URL}/auth/logout`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
    } catch (error) {
        console.error('Logout error:', error);
    }
    
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = 'index.html';
}

function addUserMessage(text) {
    const messagesDiv = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message message-user';
    messageDiv.innerHTML = `<div class="message-content">${escapeHtml(text)}</div>`;
    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function addBotMessage(text) {
    const messagesDiv = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message message-bot';
    
    // Convert markdown-style formatting
    let formattedText = text
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n/g, '<br>');
    
    messageDiv.innerHTML = `<div class="message-content">${formattedText}</div>`;
    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function closeUploadModal() {
    document.getElementById('uploadModal').style.display = 'none';
}

async function uploadFile() {
    const fileInput = document.getElementById('fileInput');
    const expenseId = document.getElementById('uploadExpenseId').textContent;
    const errorDiv = document.getElementById('uploadError');
    
    if (!fileInput.files[0]) {
        errorDiv.textContent = 'Please select a file';
        errorDiv.style.display = 'block';
        return;
    }
    
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    formData.append('expense_id', expenseId);
    
    try {
        const response = await fetch(`${API_URL}/expenses/upload`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            addBotMessage(`✅ Receipt uploaded successfully for EXP${String(expenseId).padStart(3, '0')}!`);
            closeUploadModal();
        } else {
            errorDiv.textContent = data.error;
            errorDiv.style.display = 'block';
        }
    } catch (error) {
        errorDiv.textContent = 'Upload failed';
        errorDiv.style.display = 'block';
        console.error('Error:', error);
    }
}
