# Quill

An elegant, Claude-inspired SQLite-backed exam hall management system featuring a dynamic, movie-theater-style seating UI. It allows for real-time tracking of student attendance, intelligent session countdowns, and automated absence notifications.

## ✨ Features

- **Claude-Inspired UI:** Features warm greys, cream tones, and coral accents for an aesthetically pleasing light and dark mode experience.
- **Dashboard & Live Countdown:** An overview of all exam sessions and current statistics. "In-progress" exams feature a live real-time countdown. Once the timer hits 00:00:00, the system automatically finalizes and completes the exam session.
- **Clock Day/Month:** The real-time navigation clock also intelligently displays the current day and month when you hover over it.
- **Chart Examinations (Scheduling):** Users can seamlessly chart new examinations by selecting subjects, halls, and specific time slots.
- **Dynamic Seating UI (Hall View):** Visual, interactive grid of seat assignments in real-time. Examiners can mark attendance by clicking on seats.
- **Student Portal:** Students can login using just their Register Number to view their profile, department, and chartered examination schedules.
- **Absentee Management:** Detailed view of absent students, filterable by class and subject.
- **Parent Notifications:** Built-in module to trigger automated absence notifications to parents (simulated for local use).
- **SQLite Backed:** Fully self-contained database with quick setup and sample data generation.

## 🛠 Prerequisites

Make sure you have **Python 3.8+** installed on your system. 

## 🚀 Getting Started

Follow these instructions to set up and run the system locally.

### 1. Install Dependencies

Install the required Python packages using `pip`:

```bash
pip install -r requirements.txt
```

*(This will install Flask and other required dependencies).*

### 2. Set Up the Database

The project includes a robust sample data generator. Run the `setup_database.py` script to create the SQLite database (`exam_hall.db`), tables, and populate it with realistic sample data including departments, subjects, students, exam halls, and seating arrangements:

```bash
python setup_database.py
```

### 3. Run the Application

Start the Flask development server:

```bash
python app.py
```

### 4. Access the Interface

Once the server is running, open your web browser and go to:

👉 **[http://localhost:5000](http://localhost:5000)**

## 🎮 How to Use

1. **Dashboard & Countdown:** Navigate to `http://localhost:5000/` to see the global overview. Any live sessions will display a real-time countdown showing remaining time.
2. **Schedule New Exams:** On the Dashboard, click the "Schedule Exam" button at the top right to chart new predetermined examination sessions.
3. **Student Portal:** Access the "Student Portal" from the top navigation. Students just input their Register Number to access their full charted examination schedule.
4. **Mark Attendance:** Choose an ongoing session and click "View Hall" to open the interactive seating grid. Click on individual seats to toggle a student's attendance between "Present" and "Absent". You can also mark the entire hall present with one click.
5. **Notify Parents:** Go to the "Absentees" tab of a session. From here, you can review the list of absent students, filter by department, and send automated notifications via the notification simulator.

## 📁 Project Structure

- `app.py`: Main Flask application handling routes and API responses.
- `setup_database.py`: Database schema and sample data population script.
- `requirements.txt`: Python package dependencies.
- `exam_hall.db`: The SQLite database (created after running the setup script).
- `static/`: Contains CSS styling, JavaScript, and other static assets.
- `templates/`: Contains HTML templates for the different views (Dashboard, Hall, Absentees).
- `utils/`: Contains utility modules for database operations (`db.py`) and notification handling (`notifier.py`).
