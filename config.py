
import os

class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "change-this-before-deployment"
    )

    MYSQL_HOST = "localhost"
    MYSQL_PORT = 3306
    MYSQL_USER = "root"
    MYSQL_PASSWORD = os.environ.get("DB_PASSWORD", "")
    MYSQL_DATABASE = "student_db"
