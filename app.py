"""
╔══════════════════════════════════════════════════╗
║  Quill — Flask Application                       ║
║  Elegant Exam Hall Seating Management System     ║
╚══════════════════════════════════════════════════╝

Run:  python app.py
Open: http://localhost:5000
"""

from flask import Flask, render_template, request, jsonify
from utils.db import (
    get_sessions, get_session, get_session_seats,
    toggle_attendance, mark_all_present,
    get_absentees, mark_notified, log_notification,
    get_stats, get_departments, get_subjects,
    get_student_by_credentials, get_student_exams,
    mark_session_completed
)
from utils.notifier import format_absence_message, send_email_notification

app = Flask(__name__)


# ═══════════════════════════════════════════════════
#     PAGE ROUTES (render HTML templates)
# ═══════════════════════════════════════════════════

@app.route('/')
def dashboard():
    """Dashboard page — overview of all sessions."""
    sessions = get_sessions()
    stats = get_stats()
    return render_template('index.html',
                           sessions=sessions,
                           stats=stats,
                           active_page='dashboard')


@app.route('/session/<int:session_id>/hall')
def hall_view(session_id):
    """Seat map page — BookMyShow-style grid."""
    session = get_session(session_id)
    if not session:
        return "Session not found", 404
    return render_template('hall_view.html',
                           session=session,
                           active_page='hall')


@app.route('/session/<int:session_id>/absentees')
def absentees_page(session_id):
    """Absentee tracking & notification page."""
    session = get_session(session_id)
    if not session:
        return "Session not found", 404
    departments = get_departments()
    return render_template('absentees.html',
                           session=session,
                           departments=departments,
                           active_page='absentees')

@app.route('/student', methods=['GET', 'POST'])
def student_portal():
    """Student portal for checking class info and exam schedule."""
    student_info = None
    student_exams = []
    error = None

    if request.method == 'POST':
        roll_number = request.form.get('roll_number')

        if not roll_number:
            error = "Register Number is required."
        else:
            student_info = get_student_by_credentials(roll_number)
            if student_info:
                student_exams = get_student_exams(student_info['id'])
            else:
                error = "Invalid Register Number."

    return render_template('student_portal.html',
                           student=student_info,
                           exams=student_exams,
                           error=error,
                           active_page='student')


# ═══════════════════════════════════════════════════
#     API ROUTES (return JSON)
# ═══════════════════════════════════════════════════

@app.route('/api/sessions')
def api_sessions():
    """List all exam sessions."""
    return jsonify(get_sessions())


@app.route('/api/sessions/<int:session_id>')
def api_session_detail(session_id):
    """Get single session details."""
    session = get_session(session_id)
    if not session:
        return jsonify({"error": "Not found"}), 404
    return jsonify(session)


@app.route('/api/session/<int:session_id>/seats')
def api_session_seats(session_id):
    """Get all seat assignments for a session."""
    seats = get_session_seats(session_id)
    return jsonify(seats)


@app.route('/api/session/<int:session_id>/toggle-seat', methods=['POST'])
def api_toggle_seat(session_id):
    """Toggle attendance for a specific seat."""
    data = request.get_json()
    seat_row = data.get('seat_row')
    seat_col = data.get('seat_col')

    if not seat_row or not seat_col:
        return jsonify({"error": "seat_row and seat_col required"}), 400

    result = toggle_attendance(session_id, seat_row, seat_col)
    if result is None:
        return jsonify({"error": "Seat not found"}), 404

    return jsonify(result)


@app.route('/api/session/<int:session_id>/mark-all', methods=['POST'])
def api_mark_all(session_id):
    """Mark all seats in a session as present."""
    mark_all_present(session_id)
    return jsonify({"success": True})

@app.route('/api/session/<int:session_id>/complete', methods=['POST'])
def api_complete_session(session_id):
    """Mark a session as completed when the timer hits zero."""
    mark_session_completed(session_id)
    return jsonify({"success": True})

@app.route('/api/session/<int:session_id>/absentees')
def api_absentees(session_id):
    """Get absent students for a session."""
    dept_id = request.args.get('department_id', type=int)
    absentees = get_absentees(session_id, dept_id)
    return jsonify(absentees)


@app.route('/api/notify', methods=['POST'])
def api_notify():
    """Send notification to a single parent."""
    data = request.get_json()

    assignment_id = data.get('assignment_id')
    student_name = data.get('student_name')
    roll_number = data.get('roll_number')
    parent_email = data.get('parent_email')
    subject_name = data.get('subject_name')
    exam_date = data.get('exam_date')
    start_time = data.get('start_time')
    hall_name = data.get('hall_name')

    # Format message
    message = format_absence_message(
        student_name, roll_number, subject_name,
        exam_date, start_time, hall_name
    )

    # Send (simulated for localhost)
    success = send_email_notification(
        parent_email,
        f"Absence Alert: {student_name} - {subject_name}",
        message
    )

    if success:
        # Log notification in DB
        log_notification(assignment_id, parent_email, "email", message)
        mark_notified(assignment_id)
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "error": "Send failed"}), 500


@app.route('/api/notify/bulk', methods=['POST'])
def api_notify_bulk():
    """Send notifications to all pending absent students."""
    data = request.get_json()
    session_id = data.get('session_id')
    assignment_ids = data.get('assignment_ids', [])

    # Get absentee details
    absentees = get_absentees(session_id)
    sent = 0

    for student in absentees:
        if student['id'] in assignment_ids and not student['absence_notified']:
            message = format_absence_message(
                student['student_name'], student['roll_number'],
                student['subject_name'], student['exam_date'],
                student['start_time'], student['hall_name']
            )

            success = send_email_notification(
                student['parent_email'],
                f"Absence Alert: {student['student_name']} - {student['subject_name']}",
                message
            )

            if success:
                log_notification(student['id'], student['parent_email'], "email", message)
                mark_notified(student['id'])
                sent += 1

    return jsonify({"success": True, "sent_count": sent})


@app.route('/api/stats')
def api_stats():
    """Get dashboard statistics."""
    return jsonify(get_stats())


@app.route('/api/departments')
def api_departments():
    """List all departments."""
    return jsonify(get_departments())


@app.route('/api/subjects')
def api_subjects():
    """List subjects, optionally filtered by department."""
    dept_id = request.args.get('department_id', type=int)
    return jsonify(get_subjects(dept_id))

@app.route('/api/halls')
def api_halls():
    """List all halls."""
    from utils.db import query_all
    return jsonify(query_all("SELECT * FROM halls ORDER BY name"))

@app.route('/api/session/schedule', methods=['POST'])
def api_schedule_session():
    """Schedule a new exam session."""
    data = request.get_json()
    from utils.db import execute
    
    subject_id = data.get('subject_id')
    hall_id = data.get('hall_id')
    exam_date = data.get('exam_date')
    start_time = data.get('start_time')
    end_time = data.get('end_time')
    
    if not all([subject_id, hall_id, exam_date, start_time, end_time]):
        return jsonify({"error": "Missing required fields"}), 400
        
    try:
        session_id = execute(
            """INSERT INTO exam_sessions (subject_id, hall_id, exam_date, start_time, end_time, status)
               VALUES (?, ?, ?, ?, ?, 'scheduled')""",
            (subject_id, hall_id, exam_date, start_time, end_time)
        )
        return jsonify({"success": True, "session_id": session_id})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ═══════════════════════════════════════════════════
#     RUN SERVER
# ═══════════════════════════════════════════════════

if __name__ == '__main__':
    print("\n" + "=" * 55)
    print("  🎓 Quill is running!")
    print("=" * 55)
    print("  🌐  Open: http://localhost:5000")
    print("  📋  API:  http://localhost:5000/api/sessions")
    print("=" * 55 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
