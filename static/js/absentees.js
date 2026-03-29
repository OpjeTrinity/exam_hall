/**
 * ExamHall Pro — Absentees JS (absentees.js)
 * Loads absentee data, renders cards, handles filtering,
 * notification modal, and bulk notifications.
 */

const absenteeGrid = document.getElementById('absentee-grid');
const sessionId = absenteeGrid.dataset.sessionId;
const emptyState = document.getElementById('empty-state');

let allAbsentees = [];
let currentNotifyData = null;

// ─── INIT ────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', async () => {
    await loadAbsentees();
    lucide.createIcons();
});

// ─── FETCH ABSENTEES ─────────────────────────────────

async function loadAbsentees() {
    try {
        const res = await fetch(`/api/session/${sessionId}/absentees`);
        allAbsentees = await res.json();
        renderAbsentees(allAbsentees);
    } catch (err) {
        console.error('Failed to load absentees:', err);
        absenteeGrid.innerHTML = '<p style="color:var(--accent-danger);">Failed to load data.</p>';
    }
}

// ─── RENDER CARDS ────────────────────────────────────

function renderAbsentees(list) {
    if (list.length === 0) {
        absenteeGrid.style.display = 'none';
        emptyState.style.display = 'flex';
        updateFilterStats(list);
        return;
    }

    emptyState.style.display = 'none';
    absenteeGrid.style.display = 'grid';

    absenteeGrid.innerHTML = list.map((s, i) => {
        const isNotified = s.absence_notified;
        const badgeClass = isNotified ? 'absentee-badge-sent' : 'absentee-badge-pending';
        const badgeText = isNotified ? '✓ Notified' : '⚠ Pending';

        return `
        <div class="absentee-card ${isNotified ? 'notified' : ''}" style="animation-delay: ${i * 0.05}s;" data-dept="${s.department_code}" data-name="${s.student_name.toLowerCase()}" data-roll="${s.roll_number.toLowerCase()}">
            <div class="absentee-header">
                <div>
                    <div class="absentee-name">${s.student_name}</div>
                    <div class="absentee-roll">${s.roll_number}</div>
                </div>
                <span class="absentee-badge ${badgeClass}">${badgeText}</span>
            </div>
            <div class="absentee-details">
                <div class="absentee-detail">
                    <span class="absentee-detail-label">Department</span>
                    <span class="absentee-detail-value">${s.department_name}</span>
                </div>
                <div class="absentee-detail">
                    <span class="absentee-detail-label">Semester</span>
                    <span class="absentee-detail-value">Semester ${s.semester}</span>
                </div>
                <div class="absentee-detail">
                    <span class="absentee-detail-label">Parent Email</span>
                    <span class="absentee-detail-value">${s.parent_email || 'N/A'}</span>
                </div>
                <div class="absentee-detail">
                    <span class="absentee-detail-label">Parent Phone</span>
                    <span class="absentee-detail-value">${s.parent_phone || 'N/A'}</span>
                </div>
            </div>
            <div class="absentee-actions">
                ${isNotified
                    ? `<button class="btn btn-outline btn-sm" disabled>
                        <i data-lucide="check" style="width:14px;height:14px;"></i> Already Notified
                       </button>`
                    : `<button class="btn btn-primary btn-sm" onclick='openNotifyModal(${JSON.stringify(s).replace(/'/g, "\\'")})'  id="btn-notify-${s.id}">
                        <i data-lucide="send" style="width:14px;height:14px;"></i> Send Notification
                       </button>`
                }
            </div>
        </div>
        `;
    }).join('');

    updateFilterStats(list);
    lucide.createIcons();
}

// ─── FILTER ──────────────────────────────────────────

function filterAbsentees() {
    const deptFilter = document.getElementById('filter-dept').value;
    const searchTerm = document.getElementById('filter-search').value.toLowerCase().trim();

    let filtered = allAbsentees;

    if (deptFilter) {
        filtered = filtered.filter(s => s.department_code === 
            document.getElementById('filter-dept').options[document.getElementById('filter-dept').selectedIndex].text.match(/\((\w+)\)/)?.[1]
        );
        // Alternative: filter by dept ID
        filtered = allAbsentees.filter(s => {
            // We need to match by dept string
            const optText = document.getElementById('filter-dept').options[document.getElementById('filter-dept').selectedIndex].text;
            return optText.includes(s.department_code);
        });
    }

    if (searchTerm) {
        filtered = filtered.filter(s => 
            s.student_name.toLowerCase().includes(searchTerm) ||
            s.roll_number.toLowerCase().includes(searchTerm)
        );
    }

    renderAbsentees(filtered);
}

function updateFilterStats(list) {
    const total = list.length;
    const pending = list.filter(s => !s.absence_notified).length;
    const sent = list.filter(s => s.absence_notified).length;

    document.getElementById('filter-total').textContent = total;
    document.getElementById('filter-pending').textContent = pending;
    document.getElementById('filter-sent').textContent = sent;

    // Enable/disable bulk button
    const bulkBtn = document.getElementById('btn-notify-all');
    if (bulkBtn) {
        bulkBtn.disabled = pending === 0;
    }
}

// ─── NOTIFICATION MODAL ─────────────────────────────

function openNotifyModal(studentData) {
    currentNotifyData = studentData;

    document.getElementById('modal-student-name').textContent = studentData.student_name;
    document.getElementById('modal-roll-number').textContent = studentData.roll_number;
    document.getElementById('modal-parent-email').textContent = studentData.parent_email || 'N/A';
    document.getElementById('modal-parent-phone').textContent = studentData.parent_phone || 'N/A';

    const message = `Dear Parent,

This is to inform you that your ward ${studentData.student_name} (Roll No: ${studentData.roll_number}) was ABSENT for the ${studentData.subject_name} examination held on ${studentData.exam_date} at ${studentData.start_time} in ${studentData.hall_name}.

Please contact the examination cell for further details.

Regards,
Examination Cell`;

    document.getElementById('modal-message').textContent = message;
    document.getElementById('notify-modal').style.display = 'flex';
}

function closeModal() {
    document.getElementById('notify-modal').style.display = 'none';
    currentNotifyData = null;
}

// Close modal on overlay click
document.getElementById('notify-modal')?.addEventListener('click', (e) => {
    if (e.target.id === 'notify-modal') closeModal();
});

// Close on Escape
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeModal();
});

// ─── SEND NOTIFICATION ───────────────────────────────

async function confirmSend() {
    if (!currentNotifyData) return;

    const btn = document.getElementById('modal-send-btn');
    btn.disabled = true;
    btn.innerHTML = 'Sending...';

    try {
        const res = await fetch('/api/notify', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                assignment_id: currentNotifyData.id,
                student_name: currentNotifyData.student_name,
                roll_number: currentNotifyData.roll_number,
                parent_email: currentNotifyData.parent_email,
                parent_phone: currentNotifyData.parent_phone,
                subject_name: currentNotifyData.subject_name,
                exam_date: currentNotifyData.exam_date,
                start_time: currentNotifyData.start_time,
                hall_name: currentNotifyData.hall_name
            })
        });

        const result = await res.json();

        if (result.success) {
            closeModal();
            showToast('Notification sent successfully!');
            await loadAbsentees();  // Refresh data
        } else {
            showToast('Failed to send notification', true);
        }
    } catch (err) {
        console.error('Send failed:', err);
        showToast('Network error', true);
    }

    btn.disabled = false;
    btn.innerHTML = '<i data-lucide="send" style="width:16px;height:16px;"></i> Send Notification';
    lucide.createIcons();
}

// ─── BULK NOTIFY ─────────────────────────────────────

async function notifyAll() {
    const pending = allAbsentees.filter(s => !s.absence_notified);
    if (pending.length === 0) {
        showToast('No pending notifications');
        return;
    }

    if (!confirm(`Send notifications to ${pending.length} parents?`)) return;

    const btn = document.getElementById('btn-notify-all');
    btn.disabled = true;
    btn.innerHTML = '<span>Sending...</span>';

    try {
        const res = await fetch('/api/notify/bulk', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: sessionId,
                assignment_ids: pending.map(s => s.id)
            })
        });

        const result = await res.json();
        showToast(`Sent ${result.sent_count} notifications!`);
        await loadAbsentees();
    } catch (err) {
        console.error('Bulk notify failed:', err);
        showToast('Bulk send failed', true);
    }

    btn.disabled = false;
    btn.innerHTML = '<i data-lucide="send" style="width:16px;height:16px;"></i> Send All Notifications';
    lucide.createIcons();
}

// ─── TOAST ───────────────────────────────────────────

function showToast(message, isError = false) {
    const toast = document.getElementById('toast');
    const toastMsg = document.getElementById('toast-message');

    toastMsg.textContent = message;
    toast.style.display = 'flex';

    if (isError) {
        toast.style.borderColor = 'rgba(255, 90, 90, 0.3)';
        toast.style.color = 'var(--accent-danger)';
    } else {
        toast.style.borderColor = 'rgba(0, 212, 170, 0.3)';
        toast.style.color = 'var(--accent-secondary)';
    }

    setTimeout(() => {
        toast.style.display = 'none';
    }, 3500);
}
