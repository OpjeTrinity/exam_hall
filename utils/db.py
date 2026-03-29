"""Database helper utilities for ExamHall Pro."""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "exam_hall.db")


def get_db():
    """Get a database connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def query_one(sql, params=()):
    """Execute a query and return one row as a dict."""
    conn = get_db()
    try:
        row = conn.execute(sql, params).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def query_all(sql, params=()):
    """Execute a query and return all rows as dicts."""
    conn = get_db()
    try:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def execute(sql, params=()):
    """Execute a write query and return lastrowid."""
    conn = get_db()
    try:
        cursor = conn.execute(sql, params)
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


# ─── SESSION QUERIES ─────────────────────────────────────

def get_sessions():
    """Get all exam sessions with subject and hall info."""
    return query_all("""
        SELECT es.*, 
               sub.name as subject_name, sub.code as subject_code,
               h.name as hall_name, h.building, h.total_rows, h.total_cols,
               d.name as department_name, d.code as department_code,
               COUNT(sa.id) as total_seats,
               COALESCE(SUM(sa.is_present), 0) as present_count,
               COALESCE(SUM(sa.marked_absent), 0) as absent_count
        FROM exam_sessions es
        JOIN subjects sub ON es.subject_id = sub.id
        JOIN halls h ON es.hall_id = h.id
        JOIN departments d ON sub.department_id = d.id
        LEFT JOIN seat_assignments sa ON es.id = sa.session_id
        GROUP BY es.id
        ORDER BY es.exam_date DESC, es.start_time DESC
    """)


def get_session(session_id):
    """Get a single session with full details."""
    return query_one("""
        SELECT es.*, 
               sub.name as subject_name, sub.code as subject_code,
               h.name as hall_name, h.building, h.total_rows, h.total_cols,
               d.name as department_name, d.code as department_code
        FROM exam_sessions es
        JOIN subjects sub ON es.subject_id = sub.id
        JOIN halls h ON es.hall_id = h.id
        JOIN departments d ON sub.department_id = d.id
        WHERE es.id = ?
    """, (session_id,))


# ─── SEAT QUERIES ────────────────────────────────────────

def get_session_seats(session_id):
    """Get all seat assignments for a session with student details."""
    return query_all("""
        SELECT sa.*, 
               s.roll_number, s.name as student_name, s.email, s.phone,
               s.parent_phone, s.parent_email,
               d.name as department_name, d.code as department_code,
               s.semester
        FROM seat_assignments sa
        JOIN students s ON sa.student_id = s.id
        JOIN departments d ON s.department_id = d.id
        WHERE sa.session_id = ?
        ORDER BY sa.seat_row, sa.seat_col
    """, (session_id,))


def toggle_attendance(session_id, seat_row, seat_col):
    """Toggle attendance for a specific seat. Returns the new state."""
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT id, is_present, marked_absent FROM seat_assignments WHERE session_id=? AND seat_row=? AND seat_col=?",
            (session_id, seat_row, seat_col)
        ).fetchone()

        if not row:
            return None

        new_present = 0 if row["is_present"] else 1
        new_absent = 0 if new_present else 1

        conn.execute(
            "UPDATE seat_assignments SET is_present=?, marked_absent=? WHERE id=?",
            (new_present, new_absent, row["id"])
        )
        conn.commit()
        return {"is_present": new_present, "marked_absent": new_absent}
    finally:
        conn.close()


def mark_all_present(session_id):
    """Mark all seats in a session as present."""
    execute(
        "UPDATE seat_assignments SET is_present=1, marked_absent=0 WHERE session_id=?",
        (session_id,)
    )


# ─── ABSENTEE QUERIES ───────────────────────────────────

def get_absentees(session_id, department_id=None):
    """Get all absent students for a session, optionally filtered by department."""
    sql = """
        SELECT sa.*, 
               s.roll_number, s.name as student_name, s.email, s.phone,
               s.parent_phone, s.parent_email,
               d.name as department_name, d.code as department_code,
               s.semester,
               sub.name as subject_name, sub.code as subject_code,
               es.exam_date, es.start_time, es.end_time,
               h.name as hall_name
        FROM seat_assignments sa
        JOIN students s ON sa.student_id = s.id
        JOIN departments d ON s.department_id = d.id
        JOIN exam_sessions es ON sa.session_id = es.id
        JOIN subjects sub ON es.subject_id = sub.id
        JOIN halls h ON es.hall_id = h.id
        WHERE sa.session_id = ? AND sa.marked_absent = 1
    """
    params = [session_id]

    if department_id:
        sql += " AND s.department_id = ?"
        params.append(department_id)

    sql += " ORDER BY d.code, s.roll_number"
    return query_all(sql, params)


def mark_notified(assignment_id):
    """Mark a seat assignment as notified."""
    execute(
        "UPDATE seat_assignments SET absence_notified=1 WHERE id=?",
        (assignment_id,)
    )


# ─── NOTIFICATION QUERIES ───────────────────────────────

def log_notification(assignment_id, contact, method, message, status="sent"):
    """Log a notification sent to a parent."""
    return execute(
        """INSERT INTO notifications (seat_assignment_id, parent_contact, method, message, status)
           VALUES (?, ?, ?, ?, ?)""",
        (assignment_id, contact, method, message, status)
    )


# ─── STATS ───────────────────────────────────────────────

def get_stats():
    """Get dashboard statistics."""
    stats = {}
    stats["total_sessions"] = query_one("SELECT COUNT(*) as c FROM exam_sessions")["c"]
    stats["total_students"] = query_one("SELECT COUNT(*) as c FROM students")["c"]
    stats["total_assignments"] = query_one("SELECT COUNT(*) as c FROM seat_assignments")["c"]
    stats["total_present"] = query_one("SELECT COUNT(*) as c FROM seat_assignments WHERE is_present=1")["c"]
    stats["total_absent"] = query_one("SELECT COUNT(*) as c FROM seat_assignments WHERE marked_absent=1")["c"]
    stats["total_notified"] = query_one("SELECT COUNT(*) as c FROM seat_assignments WHERE absence_notified=1")["c"]
    stats["pending_notifications"] = query_one(
        "SELECT COUNT(*) as c FROM seat_assignments WHERE marked_absent=1 AND absence_notified=0"
    )["c"]
    if stats["total_assignments"] > 0:
        stats["attendance_pct"] = round(stats["total_present"] / stats["total_assignments"] * 100, 1)
    else:
        stats["attendance_pct"] = 0
    return stats


def get_departments():
    """Get all departments."""
    return query_all("SELECT * FROM departments ORDER BY code")


def get_subjects(department_id=None):
    """Get all subjects, optionally filtered by department."""
    if department_id:
        return query_all(
            "SELECT * FROM subjects WHERE department_id=? ORDER BY code",
            (department_id,)
        )
    return query_all("SELECT * FROM subjects ORDER BY code")


# ─── STUDENT QUERIES ─────────────────────────────────────

def get_student_by_credentials(roll_number):
    """Get a student by their roll number."""
    return query_one("""
        SELECT s.*, d.name as department_name, d.code as department_code
        FROM students s
        JOIN departments d ON s.department_id = d.id
        WHERE s.roll_number = ?
    """, (roll_number,))

def get_student_exams(student_id):
    """Get all scheduled exams for a student."""
    return query_all("""
        SELECT sa.*, 
               es.exam_date, es.start_time, es.end_time, es.status,
               sub.name as subject_name, sub.code as subject_code,
               h.name as hall_name, h.building
        FROM seat_assignments sa
        JOIN exam_sessions es ON sa.session_id = es.id
        JOIN subjects sub ON es.subject_id = sub.id
        JOIN halls h ON es.hall_id = h.id
        WHERE sa.student_id = ?
        ORDER BY es.exam_date ASC, es.start_time ASC
    """, (student_id,))

def mark_session_completed(session_id):
    """Mark an exam session as completed."""
    execute("UPDATE exam_sessions SET status='completed' WHERE id=?", (session_id,))
