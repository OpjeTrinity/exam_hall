/**
 * ExamHall Pro — Seat Map JS (seatmap.js)
 * Renders the BookMyShow-style seat grid, handles hover tooltips,
 * click-to-toggle attendance, and sidebar stat updates.
 */

const grid = document.getElementById('seat-grid');
const sessionId = grid.dataset.sessionId;
const totalRows = parseInt(grid.dataset.rows);
const totalCols = parseInt(grid.dataset.cols);
const tooltip = document.getElementById('seat-tooltip');

let seatsData = {};  // Keyed by "row-col"
let statsPresent = 0;
let statsAbsent = 0;
let statsNotified = 0;
let statsTotal = 0;

// ─── INIT ────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', async () => {
    await loadSeats();
    renderGrid();
    updateSidebarStats();
    lucide.createIcons();
});

// ─── FETCH SEAT DATA ─────────────────────────────────

async function loadSeats() {
    try {
        const res = await fetch(`/api/session/${sessionId}/seats`);
        const data = await res.json();

        seatsData = {};
        statsPresent = 0;
        statsAbsent = 0;
        statsNotified = 0;
        statsTotal = 0;

        data.forEach(seat => {
            const key = `${seat.seat_row}-${seat.seat_col}`;
            seatsData[key] = seat;
            statsTotal++;
            if (seat.is_present) statsPresent++;
            if (seat.marked_absent) statsAbsent++;
            if (seat.absence_notified) statsNotified++;
        });
    } catch (err) {
        console.error('Failed to load seats:', err);
    }
}

// ─── RENDER GRID ─────────────────────────────────────

function renderGrid() {
    grid.innerHTML = '';

    // Column numbers
    const colNumbers = document.getElementById('col-numbers');
    colNumbers.innerHTML = '';

    const aisleAfter = Math.floor(totalCols / 2);

    for (let c = 1; c <= totalCols; c++) {
        const num = document.createElement('div');
        num.className = 'col-number';
        num.textContent = c;
        colNumbers.appendChild(num);

        if (c === aisleAfter) {
            const gap = document.createElement('div');
            gap.className = 'col-number aisle-gap';
            colNumbers.appendChild(gap);
        }
    }

    // Row labels
    const rowLabels = document.getElementById('row-labels');
    rowLabels.innerHTML = '';

    for (let r = 1; r <= totalRows; r++) {
        const label = document.createElement('div');
        label.className = 'row-label';
        label.textContent = String.fromCharCode(64 + r); // A, B, C...
        rowLabels.appendChild(label);
    }

    // Seats
    for (let r = 1; r <= totalRows; r++) {
        const row = document.createElement('div');
        row.className = 'seat-row';

        for (let c = 1; c <= totalCols; c++) {
            const key = `${r}-${c}`;
            const seatData = seatsData[key];

            const seat = document.createElement('div');
            seat.className = 'seat';
            seat.dataset.row = r;
            seat.dataset.col = c;

            if (seatData) {
                // Determine seat state
                if (seatData.absence_notified) {
                    seat.classList.add('seat-notified');
                } else if (seatData.marked_absent) {
                    seat.classList.add('seat-absent');
                } else if (seatData.is_present) {
                    seat.classList.add('seat-present');
                } else {
                    seat.classList.add('seat-occupied');
                }

                // Short label: initials
                const names = seatData.student_name.split(' ');
                const initials = names.map(n => n[0]).join('').substring(0, 2);
                seat.textContent = initials;

                // Hover events
                seat.addEventListener('mouseenter', (e) => showTooltip(e, seatData, r, c));
                seat.addEventListener('mouseleave', hideTooltip);

                // Click to toggle
                seat.addEventListener('click', () => toggleSeat(r, c, seat));
            } else {
                seat.classList.add('seat-empty');
            }

            row.appendChild(seat);

            // Aisle gap after middle column
            if (c === aisleAfter) {
                const aisle = document.createElement('div');
                aisle.className = 'seat-aisle';
                row.appendChild(aisle);
            }
        }

        grid.appendChild(row);
    }
}

// ─── TOOLTIP ─────────────────────────────────────────

function showTooltip(event, data, row, col) {
    const rowLetter = String.fromCharCode(64 + row);
    const seatLabel = `${rowLetter}-${col}`;

    let statusClass, statusText;
    if (data.absence_notified) {
        statusClass = 'tooltip-status-notified';
        statusText = '🔔 Notified';
    } else if (data.marked_absent) {
        statusClass = 'tooltip-status-absent';
        statusText = '✗ Absent';
    } else if (data.is_present) {
        statusClass = 'tooltip-status-present';
        statusText = '✓ Present';
    } else {
        statusClass = 'tooltip-status-occupied';
        statusText = '● Occupied';
    }

    document.getElementById('tooltip-header').innerHTML = `
        <span>👤</span> ${data.student_name}
    `;

    document.getElementById('tooltip-body').innerHTML = `
        <div class="tooltip-row">
            <span class="t-label">Roll No</span>
            <span class="t-value">${data.roll_number}</span>
        </div>
        <div class="tooltip-row">
            <span class="t-label">Dept</span>
            <span class="t-value">${data.department_name}</span>
        </div>
        <div class="tooltip-row">
            <span class="t-label">Semester</span>
            <span class="t-value">Sem ${data.semester}</span>
        </div>
        <div class="tooltip-row">
            <span class="t-label">Seat</span>
            <span class="t-value">${seatLabel}</span>
        </div>
        <div class="tooltip-row">
            <span class="t-label">Status</span>
            <span class="tooltip-status ${statusClass}">${statusText}</span>
        </div>
    `;

    tooltip.style.display = 'block';
    positionTooltip(event);
}

function positionTooltip(event) {
    const rect = tooltip.getBoundingClientRect();
    const x = event.clientX + 16;
    const y = event.clientY - rect.height - 10;

    tooltip.style.left = Math.min(x, window.innerWidth - rect.width - 20) + 'px';
    tooltip.style.top = Math.max(y, 10) + 'px';
}

function hideTooltip() {
    tooltip.style.display = 'none';
}

// Follow mouse while hovering
document.addEventListener('mousemove', (e) => {
    if (tooltip.style.display === 'block') {
        positionTooltip(e);
    }
});

// ─── TOGGLE ATTENDANCE ───────────────────────────────

async function toggleSeat(row, col, seatEl) {
    try {
        const res = await fetch(`/api/session/${sessionId}/toggle-seat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ seat_row: row, seat_col: col })
        });

        const result = await res.json();

        if (result.error) {
            console.error(result.error);
            return;
        }

        // Update local data
        const key = `${row}-${col}`;
        if (seatsData[key]) {
            seatsData[key].is_present = result.is_present;
            seatsData[key].marked_absent = result.marked_absent;
        }

        // Update seat visual
        seatEl.classList.remove('seat-occupied', 'seat-present', 'seat-absent', 'seat-notified');

        if (result.is_present) {
            seatEl.classList.add('seat-present');
        } else {
            seatEl.classList.add('seat-absent');
        }

        // Pop animation
        seatEl.classList.add('seat-pop');
        setTimeout(() => seatEl.classList.remove('seat-pop'), 300);

        // Recalculate stats
        recalcStats();
        updateSidebarStats();

    } catch (err) {
        console.error('Toggle failed:', err);
    }
}

// ─── MARK ALL PRESENT ────────────────────────────────

async function markAllPresent() {
    const btn = document.getElementById('btn-mark-all-present');
    btn.disabled = true;
    btn.innerHTML = '<span>Marking...</span>';

    try {
        await fetch(`/api/session/${sessionId}/mark-all`, { method: 'POST' });

        // Reload data and re-render
        await loadSeats();
        renderGrid();
        updateSidebarStats();
    } catch (err) {
        console.error('Mark all failed:', err);
    }

    btn.disabled = false;
    btn.innerHTML = '<i data-lucide="check-check" style="width:16px;height:16px;"></i> Mark All Present';
    lucide.createIcons();
}

// ─── STATS ───────────────────────────────────────────

function recalcStats() {
    statsPresent = 0;
    statsAbsent = 0;
    statsNotified = 0;
    statsTotal = 0;

    Object.values(seatsData).forEach(s => {
        statsTotal++;
        if (s.is_present) statsPresent++;
        if (s.marked_absent) statsAbsent++;
        if (s.absence_notified) statsNotified++;
    });
}

function updateSidebarStats() {
    const pct = statsTotal > 0 ? Math.round(statsPresent / statsTotal * 100) : 0;

    // Donut
    const circumference = 2 * Math.PI * 50; // ~314
    const offset = circumference - (pct / 100) * circumference;
    const donutFill = document.getElementById('donut-fill');
    if (donutFill) donutFill.style.strokeDashoffset = offset;

    const donutText = document.getElementById('donut-text');
    if (donutText) donutText.textContent = pct + '%';

    const donutSub = document.getElementById('donut-subtext');
    if (donutSub) donutSub.textContent = `${statsPresent}/${statsTotal}`;

    // Sidebar stats
    const elPresent = document.getElementById('stat-present');
    if (elPresent) elPresent.textContent = statsPresent;

    const elAbsent = document.getElementById('stat-absent');
    if (elAbsent) elAbsent.textContent = statsAbsent;

    const elNotified = document.getElementById('stat-notified');
    if (elNotified) elNotified.textContent = statsNotified;
}
