// Student Dashboard Script

// Check authentication
const token = localStorage.getItem('token');
const role = localStorage.getItem('role');
const userData = JSON.parse(localStorage.getItem('userData') || '{}');

if (!token || role !== 'student') {
    window.location.href = '/student/login';
}

// Set user info
document.getElementById('userName').textContent = userData.full_name || 'Student';
document.getElementById('userDetails').textContent = `${userData.department} - Year ${userData.year}`;

// Session ID for notification tracking
const sessionId = Date.now().toString();

// Load initial notifications
loadNotifications();

// Chat functionality
document.getElementById('chatForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const messageInput = document.getElementById('messageInput');
    const message = messageInput.value.trim();
    
    if (!message) return;
    
    // Add user message to chat
    addMessageToChat(message, 'user');
    messageInput.value = '';
    
    // Show typing indicator
    const typingDiv = addTypingIndicator();
    
    try {
        const response = await fetch('/student/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ 
                message,
                session_id: sessionId
            })
        });
        
        const data = await response.json();
        
        // Remove typing indicator
        typingDiv.remove();
        
        if (response.ok) {
            // Show notifications if any
            if (data.notifications && data.notifications.length > 0) {
                showNotifications(data.notifications);
            }
            
            // Add bot response
            addMessageToChat(data.response, 'bot');
        } else {
            addMessageToChat('Sorry, I encountered an error. Please try again.', 'bot');
        }
    } catch (error) {
        typingDiv.remove();
        addMessageToChat('Sorry, I could not connect. Please try again.', 'bot');
        console.error('Chat error:', error);
    }
});

function addMessageToChat(message, sender) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    
    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'message-bubble';
    bubbleDiv.textContent = message;
    
    messageDiv.appendChild(bubbleDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addTypingIndicator() {
    const chatMessages = document.getElementById('chatMessages');
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message bot';
    typingDiv.innerHTML = '<div class="message-bubble">Typing...</div>';
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return typingDiv;
}

async function loadNotifications() {
    try {
        const response = await fetch('/student/notifications', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok && data.notifications && data.notifications.length > 0) {
            showNotifications(data.notifications);
        }
    } catch (error) {
        console.error('Failed to load notifications:', error);
    }
}

function showNotifications(notifications) {
    const notifArea = document.getElementById('notifications-area');
    notifArea.style.display = 'block';
    notifArea.innerHTML = '<h4 style="margin-bottom: 1rem;">📢 Notifications</h4>';
    
    notifications.forEach(notif => {
        const notifDiv = document.createElement('div');
        notifDiv.className = 'notification-item';
        notifDiv.innerHTML = `
            <div class="notification-title">${notif.title}</div>
            <div class="notification-message">${notif.message}</div>
        `;
        notifArea.appendChild(notifDiv);
    });
}

// Notes Modal
async function showNotesModal() {
    const modal = document.getElementById('notesModal');
    modal.classList.add('active');
    
    try {
        const response = await fetch('/student/notes', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        const notesContent = document.getElementById('notesContent');
        
        if (data.notes && data.notes.length > 0) {
            let html = '<div style="max-height: 400px; overflow-y: auto;">';
            
            data.notes.forEach(note => {
                html += `
                    <div style="padding: 1rem; border-bottom: 1px solid #eee;">
                        <div style="display: flex; justify-content: space-between; align-items: start;">
                            <div>
                                <strong>${note.subject}</strong>
                                ${note.unit ? `<span style="color: #666;"> - ${note.unit}</span>` : ''}
                                <div style="font-size: 0.9rem; color: #666; margin-top: 0.25rem;">
                                    📄 ${note.filename}
                                </div>
                                <div style="font-size: 0.85rem; color: #999; margin-top: 0.25rem;">
                                    Version ${note.version} • Uploaded: ${new Date(note.uploaded_at).toLocaleDateString()}
                                </div>
                            </div>
                            <button class="btn btn-primary" onclick="downloadNote('${note.id}')">
                                ⬇️ Download
                            </button>
                        </div>
                    </div>
                `;
            });
            
            html += '</div>';
            notesContent.innerHTML = html;
        } else {
            notesContent.innerHTML = '<p style="text-align: center; padding: 2rem; color: #666;">No notes available yet.</p>';
        }
    } catch (error) {
        document.getElementById('notesContent').innerHTML = '<p style="text-align: center; color: red;">Failed to load notes</p>';
        console.error('Failed to load notes:', error);
    }
}

async function downloadNote(noteId) {
    window.open(`/student/notes/download/${noteId}?token=${token}`, '_blank');
}

// Timetable Modal
async function showTimetableModal() {
    const modal = document.getElementById('timetableModal');
    modal.classList.add('active');
    
    try {
        const response = await fetch('/student/timetable', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        const timetableContent = document.getElementById('timetableContent');
        
        if (data.periods && data.periods.length > 0) {
            let html = `<h4 style="margin-bottom: 1rem;">Day Order ${data.day_order}</h4>`;
            html += '<div style="max-height: 400px; overflow-y: auto;">';
            
            data.periods.forEach(period => {
                if (period.subject === 'BREAK') {
                    html += `
                        <div style="padding: 0.75rem; background: #f8f9fa; border-left: 4px solid #ffc107; margin-bottom: 0.5rem; border-radius: 4px;">
                            <strong>Period ${period.period}: ☕ BREAK</strong>
                        </div>
                    `;
                } else {
                    html += `
                        <div style="padding: 0.75rem; background: white; border: 1px solid #dee2e6; margin-bottom: 0.5rem; border-radius: 4px;">
                            <div><strong>Period ${period.period}: ${period.subject}</strong></div>
                            <div style="font-size: 0.9rem; color: #666; margin-top: 0.25rem;">
                                📚 ${period.subject_code} • 👨‍🏫 ${period.faculty}
                            </div>
                        </div>
                    `;
                }
            });
            
            html += '</div>';
            timetableContent.innerHTML = html;
        } else {
            timetableContent.innerHTML = '<p style="text-align: center; padding: 2rem; color: #666;">Timetable not available</p>';
        }
    } catch (error) {
        document.getElementById('timetableContent').innerHTML = '<p style="text-align: center; color: red;">Failed to load timetable</p>';
        console.error('Failed to load timetable:', error);
    }
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

function logout() {
    localStorage.clear();
    window.location.href = '/';
}

function showAlert(message, type) {
    const alertContainer = document.getElementById('alert-container');
    alertContainer.innerHTML = `
        <div class="alert alert-${type}">
            ${message}
        </div>
    `;
    
    setTimeout(() => {
        alertContainer.innerHTML = '';
    }, 5000);
}
