
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, abort
)
import pymysql
from pymysql.cursors import DictCursor
from config import Config

app = Flask(__name__)
app.config.from_object(Config)


def get_db():
    return pymysql.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE,
        cursorclass=DictCursor,
        charset="utf8"
    )


@app.route("/")
def dashboard():
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS total FROM students")
            students = cur.fetchone()["total"]

            cur.execute("SELECT COUNT(*) AS total FROM subjects")
            subjects = cur.fetchone()["total"]

            cur.execute("SELECT COUNT(*) AS total FROM marks")
            marks = cur.fetchone()["total"]

            cur.execute("SELECT COUNT(*) AS total FROM attendance")
            attendance = cur.fetchone()["total"]

            cur.execute("""
                SELECT section, COUNT(*) AS total
                FROM students
                GROUP BY section
                ORDER BY section
            """)
            sections = cur.fetchall()

        return render_template(
            "dashboard.html",
            students=students,
            subjects=subjects,
            marks=marks,
            attendance=attendance,
            sections=sections
        )
    finally:
        db.close()


@app.route("/students")
def student_list():
    search = request.args.get("search", "").strip()
    section = request.args.get("section", "").strip()

    db = get_db()
    try:
        with db.cursor() as cur:
            sql = """
                SELECT * FROM students
                WHERE full_name LIKE %s
            """
            params = ["%" + search + "%"]

            if section:
                sql += " AND section = %s"
                params.append(section)

            sql += " ORDER BY roll_no"

            cur.execute(sql, params)
            records = cur.fetchall()

        return render_template(
            "students.html",
            students=records,
            search=search,
            section=section
        )
    finally:
        db.close()


@app.route("/students/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        try:
            roll = int(request.form["roll_no"])
            name = request.form["full_name"].strip()
            section = request.form["section"]
            department = request.form["department"].strip()
            year = int(request.form["academic_year"])

            if roll <= 0 or not name or year < 1:
                raise ValueError("Invalid student details")

            db = get_db()
            try:
                with db.cursor() as cur:
                    cur.execute("""
                        INSERT INTO students
                        (student_id, roll_no, full_name,
                         section, department, academic_year)
                        VALUES (
                            (SELECT COALESCE(MAX_ID, 0) + 1
                             FROM (SELECT MAX(student_id) AS MAX_ID
                                   FROM students) AS ids),
                            %s, %s, %s, %s, %s
                        )
                    """, (roll, name, section, department, year))
                db.commit()
            finally:
                db.close()

            flash("Student added successfully.", "success")
            return redirect(url_for("student_list"))

        except ValueError:
            flash("Please enter valid student details.", "error")
        except pymysql.MySQLError as exc:
            flash("Database error: " + str(exc), "error")

    return render_template("student_form.html", student=None)


@app.route("/students/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(
                "SELECT * FROM students WHERE student_id = %s",
                (student_id,)
            )
            student = cur.fetchone()

        if not student:
            abort(404)

        if request.method == "POST":
            try:
                name = request.form["full_name"].strip()
                section = request.form["section"]
                department = request.form["department"].strip()
                year = int(request.form["academic_year"])

                if not name or year < 1:
                    raise ValueError()

                with db.cursor() as cur:
                    cur.execute("""
                        UPDATE students
                        SET full_name=%s, section=%s,
                            department=%s, academic_year=%s
                        WHERE student_id=%s
                    """, (name, section, department, year, student_id))
                db.commit()

                flash("Student updated successfully.", "success")
                return redirect(url_for("student_list"))

            except ValueError:
                flash("Please enter valid details.", "error")

        return render_template("student_form.html", student=student)
    finally:
        db.close()


@app.route("/students/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(
                "DELETE FROM students WHERE student_id=%s",
                (student_id,)
            )
        db.commit()
        flash("Student deleted successfully.", "success")
    except pymysql.MySQLError:
        db.rollback()
        flash(
            "Cannot delete this student while related marks "
            "or attendance records exist.",
            "error"
        )
    finally:
        db.close()

    return redirect(url_for("student_list"))


@app.route("/marks")
def marks_page():
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("""
                SELECT s.roll_no, s.full_name,
                       sub.subject_name, m.marks_obtained,
                       m.max_marks
                FROM marks m
                JOIN students s ON m.student_id=s.student_id
                JOIN subjects sub ON m.subject_id=sub.subject_id
                ORDER BY s.roll_no, sub.subject_id
            """)
            records = cur.fetchall()

        return render_template("marks.html", records=records)
    finally:
        db.close()


@app.route("/attendance")
def attendance_page():
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("""
                SELECT s.roll_no, s.full_name,
                       sub.subject_name,
                       a.total_classes,
                       a.attended_classes,
                       ROUND(
                           a.attended_classes * 100.0 /
                           a.total_classes, 2
                       ) AS percentage
                FROM attendance a
                JOIN students s ON a.student_id=s.student_id
                JOIN subjects sub ON a.subject_id=sub.subject_id
                ORDER BY s.roll_no
            """)
            records = cur.fetchall()

        return render_template("attendance.html", records=records)
    finally:
        db.close()


@app.route("/assistant", methods=["GET", "POST"])
def assistant():
    results = []
    message = ""

    if request.method == "POST":
        question = request.form.get("question", "").lower().strip()

        db = get_db()
        try:
            with db.cursor() as cur:
                if "below 75" in question or "shortage" in question:
                    cur.execute("""
                        SELECT s.roll_no, s.full_name,
                               a.attended_classes,
                               a.total_classes,
                               ROUND(a.attended_classes * 100.0 /
                                     a.total_classes, 2) AS percentage
                        FROM students s
                        JOIN attendance a
                        ON s.student_id=a.student_id
                        WHERE a.attended_classes * 100.0 /
                              a.total_classes < 75
                        ORDER BY percentage
                    """)
                    results = cur.fetchall()

                elif "above 80" in question or "marks" in question:
                    cur.execute("""
                        SELECT s.roll_no, s.full_name,
                               sub.subject_name,
                               m.marks_obtained
                        FROM students s
                        JOIN marks m ON s.student_id=m.student_id
                        JOIN subjects sub ON m.subject_id=sub.subject_id
                        WHERE m.marks_obtained > 80
                        ORDER BY m.marks_obtained DESC
                    """)
                    results = cur.fetchall()

                elif "count" in question or "total" in question:
                    cur.execute(
                        "SELECT COUNT(*) AS total FROM students"
                    )
                    results = [cur.fetchone()]

                elif "cse-1" in question or "cse-2" in question or \
                     "cse-3" in question or "cse-4" in question:
                    section = next(
                        (s for s in ["cse-1", "cse-2",
                                     "cse-3", "cse-4"]
                         if s in question),
                        None
                    )
                    cur.execute("""
                        SELECT roll_no, full_name, section
                        FROM students WHERE section=%s
                        ORDER BY roll_no
                    """, (section.upper(),))
                    results = cur.fetchall()

                else:
                    cur.execute("""
                        SELECT roll_no, full_name, section
                        FROM students
                        WHERE full_name LIKE %s
                           OR CAST(roll_no AS CHAR) = %s
                        ORDER BY roll_no
                    """, ("%" + question + "%", question))
                    results = cur.fetchall()

            message = str(len(results)) + " result(s) found."
        finally:
            db.close()

    return render_template(
        "query_assistant.html",
        results=results,
        message=message
    )


@app.route("/analytics")
def analytics():
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute("""
                SELECT sub.subject_name,
                       ROUND(AVG(m.marks_obtained), 2) AS average_marks
                FROM marks m
                JOIN subjects sub ON m.subject_id=sub.subject_id
                GROUP BY sub.subject_id, sub.subject_name
                ORDER BY sub.subject_id
            """)
            averages = cur.fetchall()

            cur.execute("""
                SELECT section, COUNT(*) AS total
                FROM students GROUP BY section
            """)
            sections = cur.fetchall()

        return render_template(
            "analytics.html",
            averages=averages,
            sections=sections
        )
    finally:
        db.close()


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


@app.route("/terms")
def terms():
    return render_template("terms.html")


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)
