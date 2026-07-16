// Admin Dashboard Script

// Check authentication
const token = localStorage.getItem('token');
const role = localStorage.getItem('role');
const userData = JSON.parse(localStorage.getItem('userData') || '{}');

if (!token || role !== 'admin') {
    window.location.href = '/admin/login';
}

// Set user info
document.getElementById('userName').textContent = userData.full_name || 'Admin';

// Holiday Form
document.getElementById('holidayForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = {
        date: new Date(document.getElementById('holidayDate').value).toISOString(),
        reason: document.getElementById('holidayReason').value,
        department: document.getElementById('holidayDepartment').value || null,
        year: document.getElementById('holidayYear').value ? parseInt(document.getElementById('holidayYear').value) : null
    };
    
    try {
        const response = await fetch('/admin/holidays', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Holiday announced successfully!', 'success');
            closeModal('holidayModal');
            document.getElementById('holidayForm').reset();
        } else {
            showAlert('Failed to announce holiday', 'danger');
        }
    } catch (error) {
        showAlert('Error announcing holiday', 'danger');
        console.error('Error:', error);
    }
});

// Override Form
document.getElementById('overrideForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = {
        target_date: new Date(document.getElementById('overrideDate').value).toISOString(),
        override_day_order: parseInt(document.getElementById('overrideDayOrder').value),
        reason: document.getElementById('overrideReason').value,
        department: document.getElementById('overrideDepartment').value || null,
        year: document.getElementById('overrideYear').value ? parseInt(document.getElementById('overrideYear').value) : null
    };
    
    try {
        const response = await fetch('/admin/day-order-override', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Day order override set successfully!', 'success');
            closeModal('overrideModal');
            document.getElementById('overrideForm').reset();
        } else {
            showAlert('Failed to set override', 'danger');
        }
    } catch (error) {
        showAlert('Error setting override', 'danger');
        console.error('Error:', error);
    }
});

// Notes Upload Form
document.getElementById('notesForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData();
    formData.append('file', document.getElementById('notesFile').files[0]);
    formData.append('department', document.getElementById('notesDepartment').value);
    formData.append('year', document.getElementById('notesYear').value);
    formData.append('spell', document.getElementById('notesSpell').value);
    formData.append('subject', document.getElementById('notesSubject').value);
    formData.append('unit', document.getElementById('notesUnit').value || '');
    formData.append('description', document.getElementById('notesDescription').value || '');
    
    try {
        const response = await fetch('/admin/notes/upload', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Notes uploaded successfully!', 'success');
            closeModal('notesModal');
            document.getElementById('notesForm').reset();
        } else {
            showAlert(data.detail || 'Failed to upload notes', 'danger');
        }
    } catch (error) {
        showAlert('Error uploading notes', 'danger');
        console.error('Error:', error);
    }
});

// Spell Form
document.getElementById('spellForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = {
        spell_name: document.getElementById('spellName').value,
        department: document.getElementById('spellDepartment').value,
        year: parseInt(document.getElementById('spellYear').value),
        start_date: new Date(document.getElementById('spellStartDate').value).toISOString(),
        end_date: new Date(document.getElementById('spellEndDate').value).toISOString(),
        start_day_order: parseInt(document.getElementById('spellStartDayOrder').value),
        total_day_orders: parseInt(document.getElementById('spellTotalDayOrders').value)
    };
    
    try {
        const response = await fetch('/admin/spells', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert(`Spell created successfully! ID: ${data.spell_id}`, 'success');
            closeModal('spellModal');
            document.getElementById('spellForm').reset();
        } else {
            showAlert('Failed to create spell', 'danger');
        }
    } catch (error) {
        showAlert('Error creating spell', 'danger');
        console.error('Error:', error);
    }
});

// Timetable Upload Form
document.getElementById('timetableForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData();
    formData.append('file', document.getElementById('timetableFile').files[0]);
    formData.append('spell_id', document.getElementById('timetableSpellId').value);
    formData.append('department', document.getElementById('timetableDepartment').value);
    formData.append('year', document.getElementById('timetableYear').value);
    
    try {
        const response = await fetch('/admin/timetable/upload', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert(data.message, 'success');
            closeModal('timetableModal');
            document.getElementById('timetableForm').reset();
        } else {
            showAlert(data.detail || 'Failed to upload timetable', 'danger');
        }
    } catch (error) {
        showAlert('Error uploading timetable', 'danger');
        console.error('Error:', error);
    }
});

// View Functions
async function viewHolidays() {
    try {
        const response = await fetch('/admin/holidays', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        showListModal('Holidays', data.holidays, (item) => {
            const date = new Date(item.date).toLocaleDateString();
            const scope = item.department ? `${item.department} Year ${item.year}` : 'All';
            return `
                <div style="padding: 1rem; border-bottom: 1px solid #eee;">
                    <strong>📅 ${date}</strong><br>
                    <span style="color: #666;">Reason: ${item.reason}</span><br>
                    <span style="font-size: 0.9rem; color: #999;">Scope: ${scope}</span>
                </div>
            `;
        });
    } catch (error) {
        showAlert('Failed to load holidays', 'danger');
    }
}

async function viewOverrides() {
    try {
        const response = await fetch('/admin/day-order-overrides', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        showListModal('Day Order Overrides', data.overrides, (item) => {
            const date = new Date(item.target_date).toLocaleDateString();
            const scope = item.department ? `${item.department} Year ${item.year}` : 'All';
            const status = item.applied ? '✅ Applied' : '⏳ Pending';
            return `
                <div style="padding: 1rem; border-bottom: 1px solid #eee;">
                    <strong>📅 ${date} → Day Order ${item.override_day_order}</strong><br>
                    <span style="color: #666;">Reason: ${item.reason}</span><br>
                    <span style="font-size: 0.9rem; color: #999;">Scope: ${scope} | Status: ${status}</span>
                </div>
            `;
        });
    } catch (error) {
        showAlert('Failed to load overrides', 'danger');
    }
}

async function viewNotes() {
    try {
        const response = await fetch('/admin/notes', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        showListModal('Study Notes', data.notes, (item) => {
            const date = new Date(item.uploaded_at).toLocaleDateString();
            return `
                <div style="padding: 1rem; border-bottom: 1px solid #eee;">
                    <strong>📚 ${item.subject}</strong>
                    ${item.unit ? ` - ${item.unit}` : ''}<br>
                    <span style="color: #666;">📄 ${item.filename}</span><br>
                    <span style="font-size: 0.9rem; color: #999;">
                        ${item.department} Year ${item.year} | ${item.spell} | Version ${item.version} | ${date}
                    </span>
                </div>
            `;
        });
    } catch (error) {
        showAlert('Failed to load notes', 'danger');
    }
}

async function viewSpells() {
    try {
        const response = await fetch('/admin/spells', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        showListModal('Spells (Semesters)', data.spells, (item) => {
            const startDate = new Date(item.start_date).toLocaleDateString();
            const endDate = new Date(item.end_date).toLocaleDateString();
            const status = item.is_active ? '✅ Active' : '❌ Inactive';
            return `
                <div style="padding: 1rem; border-bottom: 1px solid #eee;">
                    <strong>📖 ${item.spell_name}</strong><br>
                    <span style="color: #666;">
                        ${item.department} Year ${item.year} | ${startDate} - ${endDate}
                    </span><br>
                    <span style="font-size: 0.9rem; color: #999;">
                        Day Orders: ${item.start_day_order} to ${item.total_day_orders} | Status: ${status} | ID: ${item.id}
                    </span>
                </div>
            `;
        });
    } catch (error) {
        showAlert('Failed to load spells', 'danger');
    }
}

async function viewStudents() {
    try {
        const response = await fetch('/admin/students', {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        showListModal('Students', data.students, (item) => {
            return `
                <div style="padding: 1rem; border-bottom: 1px solid #eee;">
                    <strong>👨‍🎓 ${item.full_name}</strong><br>
                    <span style="color: #666;">Roll Number: ${item.roll_number}</span><br>
                    <span style="font-size: 0.9rem; color: #999;">
                        ${item.department} Year ${item.year} | ${item.email} | ${item.phone}
                    </span>
                </div>
            `;
        });
    } catch (error) {
        showAlert('Failed to load students', 'danger');
    }
}

// Modal Functions
function showHolidayModal() {
    document.getElementById('holidayModal').classList.add('active');
}

function showOverrideModal() {
    document.getElementById('overrideModal').classList.add('active');
}

function showNotesModal() {
    document.getElementById('notesModal').classList.add('active');
}

function showSpellModal() {
    document.getElementById('spellModal').classList.add('active');
}

function showTimetableModal() {
    document.getElementById('timetableModal').classList.add('active');
}

function showListModal(title, items, renderFn) {
    const modal = document.getElementById('listModal');
    document.getElementById('listModalTitle').textContent = title;
    
    let content = '<div style="max-height: 500px; overflow-y: auto;">';
    
    if (items && items.length > 0) {
        items.forEach(item => {
            content += renderFn(item);
        });
    } else {
        content += '<p style="text-align: center; padding: 2rem; color: #666;">No items found</p>';
    }
    
    content += '</div>';
    document.getElementById('listModalContent').innerHTML = content;
    modal.classList.add('active');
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
