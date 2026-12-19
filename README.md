# Workout Tracker (Oracle / SQL*Plus Edition)

A menu-driven Python console application for exercise and workout management, configured for Oracle Database.

## Features
- Exercise catalogue: add, list and search exercises.
- Workout sessions: start, add exercise details, and complete sessions.
- Date/time tracking and automatic workout duration calculation.
- Daily and rolling seven-day progress summaries.
- Oracle Database (`oracledb`) support and repeatable sample-data seeder.
- Public wger exercise API integration.
- Automated tests with pytest.

## Requirements
- Python 3.10+
- Oracle Database (accessible via SQL*Plus / `oracledb`)
- Internet connection for API import

## Setup (Windows PowerShell)
1. Extract this ZIP and open the `WorkoutTracker` folder in VS Code.
2. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Open `.env` and update your Oracle username, password, and DSN (`host:port/service_name`):

   ```env
   DB_USER=system
   DB_PASSWORD=your_oracle_password
   DB_DSN=localhost:1521/XEPDB1
   ```

5. Ensure your Oracle Database service is running.
6. Create the tables:

   ```powershell
   python database.py
   ```

7. Insert sample categories and exercises:

   ```powershell
   python -m seeders.exercise_seeder
   ```

8. Start the application:

   ```powershell
   python main.py
   ```

## Note on Subfolders (`services/`, `seeders/`, `api/`, `tests/`)
Copy your existing `services/`, `seeders/`, `api/`, and `tests/` folders into this `WorkoutTracker/` folder (or copy these updated root files directly into your existing `WorkoutTracker/` folder, replacing the originals). If any queries inside `services/` or `seeders/` still use MySQL `%s` placeholders, update them to Oracle `:1`, `:2` bind variables.
