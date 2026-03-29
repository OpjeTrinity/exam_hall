#!/usr/bin/env python3
"""
=============================================================
  Quill — Database Setup & Sample Data Generator
=============================================================
  Run this script to create the SQLite database with all
  tables and populate it with realistic sample data.

  Usage:
      python setup_database.py

  Output:
      exam_hall.db (SQLite database file)
=============================================================
"""

import sqlite3
import random
import os

DB_NAME = "exam_hall.db"

# ─── TABLE CREATION SQL ──────────────────────────────────────

SCHEMA_SQL = """
-- Departments / Classes
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    code TEXT NOT NULL UNIQUE
);

-- Subjects
CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    code TEXT NOT NULL UNIQUE,
    department_id INTEGER NOT NULL,
    semester INTEGER NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(id)
);

-- Students
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_number TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    parent_phone TEXT,
    parent_email TEXT,
    department_id INTEGER NOT NULL,
    semester INTEGER NOT NULL,
    dob TEXT,
    photo_url TEXT,
    FOREIGN KEY (department_id) REFERENCES departments(id)
);

-- Exam Halls
CREATE TABLE IF NOT EXISTS halls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    building TEXT,
    total_rows INTEGER NOT NULL,
    total_cols INTEGER NOT NULL
);

-- Exam Sessions
CREATE TABLE IF NOT EXISTS exam_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL,
    hall_id INTEGER NOT NULL,
    exam_date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    status TEXT DEFAULT 'scheduled',
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (subject_id) REFERENCES subjects(id),
    FOREIGN KEY (hall_id) REFERENCES halls(id)
);

-- Seat Assignments
CREATE TABLE IF NOT EXISTS seat_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    seat_row INTEGER NOT NULL,
    seat_col INTEGER NOT NULL,
    is_present INTEGER DEFAULT 0,
    marked_absent INTEGER DEFAULT 0,
    absence_notified INTEGER DEFAULT 0,
    FOREIGN KEY (session_id) REFERENCES exam_sessions(id),
    FOREIGN KEY (student_id) REFERENCES students(id),
    UNIQUE(session_id, seat_row, seat_col),
    UNIQUE(session_id, student_id)
);

-- Notification Log
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seat_assignment_id INTEGER NOT NULL,
    parent_contact TEXT NOT NULL,
    method TEXT NOT NULL,
    message TEXT NOT NULL,
    sent_at TEXT DEFAULT (datetime('now')),
    status TEXT DEFAULT 'sent',
    FOREIGN KEY (seat_assignment_id) REFERENCES seat_assignments(id)
);
"""

# ─── SAMPLE DATA ─────────────────────────────────────────────

DEPARTMENTS = [
    ("Computer Science", "CS"),
    ("Electronics & Communication", "EC"),
    ("Mechanical Engineering", "ME"),
    ("Civil Engineering", "CV"),
]

SUBJECTS = [
    # (name, code, department_index (0-based), semester)
    ("Data Structures & Algorithms", "CS301", 0, 3),
    ("Operating Systems", "CS501", 0, 5),
    ("Digital Signal Processing", "EC302", 1, 3),
    ("VLSI Design", "EC502", 1, 5),
    ("Thermodynamics", "ME301", 2, 3),
    ("Machine Design", "ME501", 2, 5),
    ("Structural Analysis", "CV301", 3, 3),
    ("Geotechnical Engineering", "CV501", 3, 5),
]

# Realistic Indian student names
FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun",
    "Sai", "Reyansh", "Ayaan", "Krishna", "Ishaan",
    "Ananya", "Diya", "Myra", "Saanvi", "Aanya",
    "Aadhya", "Isha", "Kavya", "Riya", "Priya",
    "Rahul", "Amit", "Rohit", "Sneha", "Pooja",
    "Vikram", "Neha", "Deepak", "Shruti", "Kiran",
    "Rohan", "Megha", "Suresh", "Lakshmi", "Ganesh",
    "Harsha", "Divya", "Rajesh", "Swathi", "Manoj",
    "Varun", "Anjali", "Nikhil", "Meera", "Siddharth",
    "Tanvi", "Akash", "Nandini", "Pranav", "Bhavya",
    "Chetan", "Rashmi", "Vishal", "Pallavi", "Sachin",
    "Madhavi", "Tarun", "Shweta", "Naveen", "Jyothi",
    "Pavan", "Sangeetha", "Arun", "Keerthi", "Mohan",
    "Sowmya", "Ravi", "Tejaswini", "Karthik", "Chaitra",
    "Prashanth", "Lavanya", "Suhas", "Raksha", "Girish",
    "Sahana", "Darshan", "Akshata", "Hemanth", "Chandana",
]

LAST_NAMES = [
    "Sharma", "Patel", "Reddy", "Kumar", "Singh",
    "Nair", "Rao", "Gupta", "Verma", "Iyer",
    "Joshi", "Desai", "Hegde", "Bhat", "Patil",
    "Kulkarni", "Shetty", "Gowda", "Acharya", "Naik",
    "Mishra", "Pillai", "Menon", "Prasad", "Murthy",
]

PARENT_FIRST_NAMES = [
    "Ramesh", "Suresh", "Mahesh", "Naresh", "Ganesh",
    "Rajendra", "Mohan", "Srinivas", "Venkatesh", "Prakash",
    "Sunita", "Savita", "Rekha", "Meena", "Kamala",
    "Pushpa", "Radha", "Usha", "Vijaya", "Shobha",
]

HALLS = [
    ("Hall A — Ground Floor", "Main Academic Block", 6, 8),
    ("Hall B — First Floor", "Main Academic Block", 5, 10),
    ("Hall C — Seminar Room", "Science Block", 4, 6),
]

EXAM_SESSIONS = [
    # (subject_index, hall_index, date, start, end, status)
    (0, 0, "2026-03-28", "09:00", "12:00", "in_progress"),   # DSA in Hall A
    (2, 1, "2026-03-28", "09:00", "12:00", "in_progress"),   # DSP in Hall B
    (4, 2, "2026-03-28", "14:00", "17:00", "scheduled"),     # Thermo in Hall C
]


def create_database():
    """Create the database and all tables."""
    # Remove existing database to start fresh
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
        print(f"  🗑️  Removed existing '{DB_NAME}'")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.executescript(SCHEMA_SQL)
    conn.commit()
    print(f"  ✅ Created database '{DB_NAME}' with all tables")
    return conn


def insert_departments(cursor):
    """Insert department records."""
    for name, code in DEPARTMENTS:
        cursor.execute(
            "INSERT INTO departments (name, code) VALUES (?, ?)",
            (name, code)
        )
    print(f"  ✅ Inserted {len(DEPARTMENTS)} departments")


def insert_subjects(cursor):
    """Insert subject records."""
    for name, code, dept_idx, sem in SUBJECTS:
        cursor.execute(
            "INSERT INTO subjects (name, code, department_id, semester) VALUES (?, ?, ?, ?)",
            (name, code, dept_idx + 1, sem)
        )
    print(f"  ✅ Inserted {len(SUBJECTS)} subjects")


def insert_students(cursor):
    """Insert 80 students — 20 per department with realistic data."""
    random.seed(42)  # Reproducible results
    student_count = 0

    used_names = set()
    name_pool = []
    for fn in FIRST_NAMES:
        for ln in LAST_NAMES:
            name_pool.append(f"{fn} {ln}")
    random.shuffle(name_pool)

    for dept_idx, (dept_name, dept_code) in enumerate(DEPARTMENTS):
        dept_id = dept_idx + 1
        for i in range(1, 21):
            # Roll number format: 1XX21XX###
            roll_number = f"1{dept_code}21{dept_code}{str(i).zfill(3)}"

            # Pick a unique name
            name = name_pool[student_count]

            # Generate realistic contact info
            phone = f"+91 {random.randint(70000, 99999)} {random.randint(10000, 99999)}"
            email = f"{name.lower().replace(' ', '.')}{random.randint(1,99)}@college.edu.in"

            parent_name = random.choice(PARENT_FIRST_NAMES)
            parent_phone = f"+91 {random.randint(70000, 99999)} {random.randint(10000, 99999)}"
            parent_email = f"{parent_name.lower()}.{name.split()[-1].lower()}{random.randint(1,50)}@gmail.com"

            semester = random.choice([3, 5])
            
            # Generate random DOB (approx for an undergrad)
            birth_year = random.randint(2003, 2006)
            birth_month = random.randint(1, 12)
            birth_day = random.randint(1, 28)
            dob = f"{birth_year}-{birth_month:02d}-{birth_day:02d}"

            cursor.execute(
                """INSERT INTO students 
                   (roll_number, name, email, phone, parent_phone, parent_email, department_id, semester, dob, photo_url)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (roll_number, name, email, phone, parent_phone, parent_email, dept_id, semester, dob, None)
            )
            student_count += 1

    print(f"  ✅ Inserted {student_count} students across {len(DEPARTMENTS)} departments")


def insert_halls(cursor):
    """Insert exam hall records."""
    for name, building, rows, cols in HALLS:
        cursor.execute(
            "INSERT INTO halls (name, building, total_rows, total_cols) VALUES (?, ?, ?, ?)",
            (name, building, rows, cols)
        )
    print(f"  ✅ Inserted {len(HALLS)} exam halls")


def insert_exam_sessions(cursor):
    """Insert exam session records."""
    for subj_idx, hall_idx, date, start, end, status in EXAM_SESSIONS:
        cursor.execute(
            """INSERT INTO exam_sessions 
               (subject_id, hall_id, exam_date, start_time, end_time, status)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (subj_idx + 1, hall_idx + 1, date, start, end, status)
        )
    print(f"  ✅ Inserted {len(EXAM_SESSIONS)} exam sessions")


def insert_seat_assignments(cursor):
    """
    Assign students to seats in each session.
    Mix departments to simulate real exam seating arrangement.
    Mark ~80% as present and ~20% as absent.
    """
    random.seed(42)

    # Get all students
    cursor.execute("SELECT id, department_id, semester FROM students ORDER BY id")
    all_students = cursor.fetchall()

    total_assignments = 0

    for session_idx, (subj_idx, hall_idx, date, start, end, status) in enumerate(EXAM_SESSIONS):
        session_id = session_idx + 1
        hall_rows = HALLS[hall_idx][2]
        hall_cols = HALLS[hall_idx][3]
        capacity = hall_rows * hall_cols

        # Select a random subset of students for this session
        # Mix departments for realistic exam seating
        num_students = min(capacity - random.randint(3, 8), len(all_students))
        selected_students = random.sample(all_students, num_students)

        # Shuffle to mix departments
        random.shuffle(selected_students)

        seat_index = 0
        for row in range(1, hall_rows + 1):
            for col in range(1, hall_cols + 1):
                if seat_index >= len(selected_students):
                    break

                student_id = selected_students[seat_index][0]

                # Determine attendance: ~80% present, ~20% absent
                is_present = 1 if random.random() < 0.80 else 0
                marked_absent = 1 if not is_present and status == "in_progress" else 0

                # Some absent students already notified (for demo variety)
                absence_notified = 1 if marked_absent and random.random() < 0.3 else 0

                try:
                    cursor.execute(
                        """INSERT INTO seat_assignments 
                           (session_id, student_id, seat_row, seat_col, is_present, marked_absent, absence_notified)
                           VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (session_id, student_id, row, col, is_present, marked_absent, absence_notified)
                    )
                    total_assignments += 1
                except sqlite3.IntegrityError:
                    # Skip duplicate student assignments
                    pass

                seat_index += 1

    print(f"  ✅ Created {total_assignments} seat assignments across {len(EXAM_SESSIONS)} sessions")


def insert_sample_notifications(cursor):
    """Insert a few sample notification records for already-notified absentees."""
    cursor.execute("""
        SELECT sa.id, s.name, s.roll_number, s.parent_email, s.parent_phone,
               sub.name as subject_name, es.exam_date, es.start_time, h.name as hall_name
        FROM seat_assignments sa
        JOIN students s ON sa.student_id = s.id
        JOIN exam_sessions es ON sa.session_id = es.id
        JOIN subjects sub ON es.subject_id = sub.id
        JOIN halls h ON es.hall_id = h.id
        WHERE sa.absence_notified = 1
    """)
    notified = cursor.fetchall()

    count = 0
    for row in notified:
        sa_id, name, roll, parent_email, parent_phone, subject, date, time, hall = row

        message = (
            f"Dear Parent,\n\n"
            f"This is to inform you that your ward {name} "
            f"(Roll No: {roll}) was ABSENT for the "
            f"{subject} examination held on {date} at {time} "
            f"in {hall}.\n\n"
            f"Please contact the examination cell for further details.\n\n"
            f"Regards,\nExamination Cell"
        )

        cursor.execute(
            """INSERT INTO notifications 
               (seat_assignment_id, parent_contact, method, message, status)
               VALUES (?, ?, ?, ?, ?)""",
            (sa_id, parent_email, "email", message, "sent")
        )
        count += 1

    print(f"  ✅ Inserted {count} sample notification records")


def print_summary(cursor):
    """Print a summary of the database contents."""
    print("\n" + "═" * 55)
    print("  📊 DATABASE SUMMARY")
    print("═" * 55)

    tables = [
        ("departments", "Departments"),
        ("subjects", "Subjects"),
        ("students", "Students"),
        ("halls", "Exam Halls"),
        ("exam_sessions", "Exam Sessions"),
        ("seat_assignments", "Seat Assignments"),
        ("notifications", "Notifications"),
    ]

    for table, label in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"  {'📁' if count > 0 else '📂'} {label:<20} → {count} records")

    # Attendance stats
    cursor.execute("SELECT COUNT(*) FROM seat_assignments WHERE is_present = 1")
    present = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM seat_assignments WHERE marked_absent = 1")
    absent = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM seat_assignments")
    total = cursor.fetchone()[0]

    print(f"\n  📈 Attendance: {present}/{total} present ({present/total*100:.1f}%)")
    print(f"  📉 Absent:     {absent}/{total} marked absent ({absent/total*100:.1f}%)")

    # Per-session breakdown
    print("\n  📋 SESSION BREAKDOWN:")
    cursor.execute("""
        SELECT es.id, sub.name, h.name, es.exam_date, es.status,
               COUNT(sa.id) as total_seats,
               SUM(sa.is_present) as present_count,
               SUM(sa.marked_absent) as absent_count
        FROM exam_sessions es
        JOIN subjects sub ON es.subject_id = sub.id
        JOIN halls h ON es.hall_id = h.id
        LEFT JOIN seat_assignments sa ON es.id = sa.session_id
        GROUP BY es.id
    """)
    for row in cursor.fetchall():
        sid, subj, hall, date, status, total, pres, abst = row
        pres = pres or 0
        abst = abst or 0
        bar_len = 20
        filled = int((pres / total) * bar_len) if total > 0 else 0
        bar = "█" * filled + "░" * (bar_len - filled)
        print(f"     Session {sid}: {subj}")
        print(f"       Hall: {hall} | Date: {date} | Status: {status}")
        print(f"       [{bar}] {pres}/{total} present, {abst} absent")

    print("\n" + "═" * 55)


def main():
    print("\n" + "═" * 55)
    print("  🎓 Quill — Database Setup")
    print("═" * 55 + "\n")

    conn = create_database()
    cursor = conn.cursor()

    print("\n  📦 Inserting sample data...\n")
    insert_departments(cursor)
    insert_subjects(cursor)
    insert_students(cursor)
    insert_halls(cursor)
    insert_exam_sessions(cursor)
    insert_seat_assignments(cursor)
    insert_sample_notifications(cursor)

    conn.commit()
    print_summary(cursor)

    conn.close()
    print(f"\n  ✨ Database '{DB_NAME}' is ready!")
    print(f"  📂 Location: {os.path.abspath(DB_NAME)}")
    print(f"\n  Next step: Run 'python app.py' to start the server\n")


if __name__ == "__main__":
    main()
