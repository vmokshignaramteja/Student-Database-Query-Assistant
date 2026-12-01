# Student Database Query Assistant

<p align="center">
  <strong>A Flask and MySQL web application for managing student academic records and answering common database queries.</strong>
</p>

<p align="center">
  <img src="project_assets/architecture_diagram.png" alt="System architecture" width="850">
</p>

## 1. Project Overview

The **Student Database Query Assistant** is a web-based academic database management project developed for DBMS. It brings student information, subject details, marks, attendance, and basic academic analytics into one interface.

The application connects a Flask backend to a MySQL database. Authenticated users can view records, while administrator accounts can perform permitted record-management operations. A query assistant provides predefined searches for common student and academic questions and can export the latest result as a CSV file.

This project demonstrates relational database design, primary and foreign keys, SQL joins, aggregate functions, CRUD operations, authentication, and a web-based interface.

## 2. Problem Statement

Student information is often maintained in separate records for personal details, subjects, marks, and attendance. Searching across these records manually can take time and may make it harder to identify attendance shortages or compare subject performance.

This project provides a single application to organize these related records and retrieve selected information through predefined queries.

## 3. Objectives

- Maintain student and subject information in a relational database.
- Link marks and attendance records to the relevant student and subject.
- Support controlled creation, viewing, updating, and deletion of records.
- Provide predefined searches for common academic questions.
- Display subject-level and section-level summaries.
- Demonstrate relational database concepts through a working Flask application.

## 4. Main Features

| Module | What it does |
|---|---|
| Login and roles | Authenticates users with administrator or viewer access |
| Dashboard | Provides the main navigation and overview |
| Student management | Lists, searches, adds, edits, and deletes student records (admin actions are restricted) |
| Subject management | Lists subjects and supports adding and deleting subjects for administrators |
| Marks management | Displays marks and supports add, edit, and delete operations for administrators |
| Attendance management | Displays attendance and supports add, edit, and delete operations for administrators |
| Query assistant | Runs predefined searches for student counts, sections, marks above 80, attendance below 75%, and student name/roll lookup |
| CSV export | Exports the latest query result |
| Analytics | Shows subject mark averages, minimum/maximum marks, section counts, and attendance-shortage summary |
| ER diagram | Displays the database relationship diagram in the application |
| Policy pages | Includes privacy policy and terms pages |

**Query assistant note:** This is a predefined-pattern query assistant, not an unrestricted natural-language-to-SQL engine. It maps supported phrases to parameterized SQL statements.

## 5. Technology Stack

- **Backend:** Python, Flask
- **Database connector:** PyMySQL
- **Database:** MySQL (the supplied schema is written for MySQL 5.5+)
- **Frontend:** HTML, CSS, JavaScript, Jinja templates
- **Data export:** CSV using Python's standard library

The dependency versions specified in `requirements.txt` are Flask 3.0.3 and PyMySQL 1.2.4.

## 6. System Architecture

The browser sends requests to the Flask application. Flask checks authentication and permissions, executes parameterized SQL through PyMySQL, receives rows from MySQL, and renders the result using Jinja templates. The query assistant can also create a CSV download from its latest result.

![System architecture](project_assets/architecture_diagram.png)

### Architecture flow

1. User opens the application in a browser.
2. Flask handles the route and checks login/role requirements.
3. The application executes the required SQL using PyMySQL.
4. MySQL returns the requested records or aggregate results.
5. Flask renders the page or returns a CSV file.

## 7. Database Design

The core academic schema contains four related tables:

- `students`: student identity and academic grouping.
- `subjects`: subject names, codes, and maximum marks.
- `marks`: a student's marks for a subject.
- `attendance`: classes attended and total classes for a student in a subject.

The application also creates an `app_users` table for login credentials and roles when it initializes authentication. The reference DDL file `database/schema_mysql55.sql` defines the four core academic tables; it notes that `app_users` is created by the application.

### Entity Relationship Diagram

![Entity relationship diagram](project_assets/er_diagram.png)

### ER diagram (Mermaid)

```mermaid
erDiagram
    STUDENTS ||--o{ MARKS : receives
    SUBJECTS ||--o{ MARKS : contains
    STUDENTS ||--o{ ATTENDANCE : has
    SUBJECTS ||--o{ ATTENDANCE : records

    STUDENTS {
        int student_id PK
        int roll_no UK
        varchar full_name
        varchar section
        varchar department
        int academic_year
    }

    SUBJECTS {
        int subject_id PK
        varchar subject_name
        varchar subject_code UK
        int max_marks
    }

    MARKS {
        int mark_id PK
        int student_id FK
        int subject_id FK
        int marks_obtained
        int max_marks
    }

    ATTENDANCE {
        int attendance_id PK
        int student_id FK
        int subject_id FK
        int total_classes
        int attended_classes
    }
```

### Keys and relationships

- `students.student_id` is the primary key for students.
- `subjects.subject_id` is the primary key for subjects.
- `marks.mark_id` and `attendance.attendance_id` are primary keys for their respective records.
- `marks.student_id` references `students.student_id`.
- `marks.subject_id` references `subjects.subject_id`.
- `attendance.student_id` references `students.student_id`.
- `attendance.subject_id` references `subjects.subject_id`.
- The schema also defines unique constraints on student roll number, subject code, and each student-subject pair in marks and attendance.

## 8. Query Assistant

The query assistant recognizes a set of supported question patterns and maps them to predefined SQL queries.

Examples of supported searches:

| Example input | Result |
|---|---|
| `count students` or `total students` | Total number of students |
| `CSE-2` | Students in the CSE-2 section |
| `below 75` or `shortage` | Attendance records below 75% |
| `above 80` or `marks` | Marks greater than 80 |
| A student's name or roll number | Matching student record |

The query assistant uses parameterized SQL for user-provided search values. It does not accept arbitrary SQL entered by the user.

## 9. Application Workflow

![Application workflow](project_assets/workflow_diagram.png)

1. User signs in.
2. The application loads the dashboard.
3. The user opens the required module.
4. Flask checks the user's access level.
5. Data is read from or written to MySQL.
6. The result is displayed in the browser; query results may be exported as CSV.

## 10. Project Structure

```text
Student_Database_Query_Assistant/
├── app.py
├── config.py
├── requirements.txt
├── test_db.py
├── database/
│   └── schema_mysql55.sql
├── project_assets/
│   ├── architecture_diagram.png
│   ├── er_diagram.png
│   └── workflow_diagram.png
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   ├── favicon.svg
│   └── images/
└── templates/
    ├── analytics.html
    ├── attendance.html
    ├── attendance_form.html
    ├── base.html
    ├── dashboard.html
    ├── er_diagram.html
    ├── error.html
    ├── login.html
    ├── marks.html
    ├── marks_form.html
    ├── privacy.html
    ├── query_assistant.html
    ├── student_form.html
    ├── students.html
    ├── subject_form.html
    ├── subjects.html
    └── terms.html
```

## 11. Setup and Installation

### Requirements

- Python installed and available from PowerShell.
- MySQL server running.
- A MySQL database named `student_db` with the required academic tables.
- Git is optional for cloning the repository.

### Clone the repository

```bash
git clone https://github.com/vmokshignaramteja/Student-Database-Query-Assistant.git
cd Student-Database-Query-Assistant
```

### Create and activate a virtual environment (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Configure database connection

The application reads these environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `MYSQL_HOST` | `localhost` | MySQL server host |
| `MYSQL_PORT` | `3306` | MySQL server port |
| `MYSQL_USER` | `root` | MySQL username |
| `DB_PASSWORD` | empty | MySQL password |
| `MYSQL_DATABASE` | `student_db` | Database name |
| `SECRET_KEY` | generated at startup | Flask session signing key |
| `ADMIN_PASSWORD` | development default if unset | Initial administrator password |
| `VIEWER_PASSWORD` | development default if unset | Initial viewer password |

Set the values in PowerShell before starting the app. The following prompts keep passwords from being written into this README or source files:

```powershell
$env:MYSQL_HOST = "localhost"
$env:MYSQL_PORT = "3306"
$env:MYSQL_USER = "root"
$env:MYSQL_DATABASE = "student_db"
$env:DB_PASSWORD = Read-Host "MySQL password"
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
$env:ADMIN_PASSWORD = Read-Host "Set initial admin password"
$env:VIEWER_PASSWORD = Read-Host "Set initial viewer password"
```

### Database setup

The file `database/schema_mysql55.sql` contains reference DDL for creating the four core academic tables on MySQL 5.5 or later.

**Important:** Back up an existing database and inspect its current table definitions before running the script. Do not run the reference DDL over an existing database without checking for conflicts or data loss.

### Run the application

```powershell
python app.py
```

Open the local address:

**http://127.0.0.1:5050**

The application source starts Flask on port `5050`.

## 12. Authentication and Security Notes

The source includes password hashing with Werkzeug, role checks for administrator operations, parameterized SQL statements, CSRF tokens for form POST requests, and HTTP-only session cookies.

This is an academic demonstration, not a production-ready student information system. Configure strong unique passwords and a persistent secret key before use. Do not commit `.env` files, passwords, database credentials, or private student information.

For a public deployment, additional work is recommended: HTTPS, login throttling, account management and password reset, audit logging, secure secret management, backups, privacy/legal review, and security testing.

## 13. Testing

The archive includes `test_db.py`, which is a database connectivity test script. Run it after configuring the MySQL environment variables:

```powershell
python test_db.py
```

Before a project demonstration, manually verify:

- Login as administrator and viewer.
- Viewer access restrictions on create, update, and delete actions.
- Student and subject management.
- Adding, editing, and deleting marks and attendance.
- Query assistant results for each supported pattern.
- CSV export after running a query.
- Analytics summaries and ER diagram page.
- Database connection failure handling.

Do not treat this checklist as proof that every test has passed. Record the actual results from your own test run and add genuine screenshots to the report or README.

## 14. Sample Data and Data Accuracy

The project history describes an 80-student demonstration dataset with 4 subjects, 320 marks rows, and 320 attendance rows. The student names and academic values are fictional sample data, not an official class roster. Replace them with an approved dataset before presenting them as real student records.

## 15. Limitations

- The query assistant supports predefined question patterns rather than unrestricted natural-language SQL.
- The project is designed as a local academic demonstration.
- The reference schema does not include a complete production-grade student information lifecycle.
- Production deployment requires additional operational and security controls.
- The repository does not currently include verified live application screenshots.

## 16. Future Enhancements

- Add more predefined query patterns and richer filters.
- Add charts and downloadable reports for academic performance.
- Add account administration, password reset, and login throttling.
- Add audit logs for record changes.
- Add database backup and restore workflows.
- Add automated tests for routes, permissions, and database operations.
- Deploy with HTTPS and production-grade configuration.

## 17. Group Details

**Project:** Student Database Query Assistant  
**Subject:** Database Management Systems (DBMS)  
**Group:** 10  
**Roll number range:** 73–80  
**Submitting student's roll number:** 77  

| Roll number | Group member name |
|---:|---|
| 73 | Add member name |
| 74 | Add member name |
| 75 | Add member name |
| 76 | Add member name |
| 77 | Vaduguru Mokshigna Ram Teja |
| 78 | Add member name |
| 79 | Add member name |
| 80 | Add member name |

**Institution:** Add the official institution name.

## 18. References

- Flask documentation: https://flask.palletsprojects.com/
- MySQL documentation: https://dev.mysql.com/doc/
- PyMySQL documentation: https://pymysql.readthedocs.io/
- GitHub Flavored Markdown: https://github.github.com/gfm/
- Mermaid diagrams: https://mermaid.js.org/

---

<p align="center">
  <strong>Student Database Query Assistant</strong><br>
  DBMS Academic Project · Group 10
</p>
