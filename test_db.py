
import pymysql
from config import Config

try:
    connection = pymysql.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE,
        charset="utf8"
    )

    print("================================")
    print("MYSQL CONNECTION SUCCESSFUL")
    print("================================")

    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM subjects")
    subjects = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM marks")
    marks = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM attendance")
    attendance = cursor.fetchone()[0]

    print("Students:", students)
    print("Subjects:", subjects)
    print("Marks:", marks)
    print("Attendance:", attendance)

    cursor.close()
    connection.close()

except Exception as error:
    print("DATABASE CONNECTION FAILED")
    print("Reason:", error)
