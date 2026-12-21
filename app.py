
from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

# Database connection
def get_db_connection():
    conn = sqlite3.connect("students.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create database and table automatically
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            python INTEGER NOT NULL,
            english INTEGER NOT NULL,
            computer INTEGER NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Get all students
@app.route("/api/students", methods=["GET"])
def get_students():
    conn = get_db_connection()

    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    conn.close()

    result = []

    for student in students:
        total = (
            student["python"]
            + student["english"]
            + student["computer"]
        )

        percentage = round(total / 3, 2)

        if percentage >= 90:
            grade = "A+"
        elif percentage >= 80:
            grade = "A"
        elif percentage >= 70:
            grade = "B"
        elif percentage >= 60:
            grade = "C"
        elif percentage >= 40:
            grade = "D"
        else:
            grade = "F"

        status = "PASS" if min(
            student["python"],
            student["english"],
            student["computer"]
        ) >= 33 else "FAIL"

        result.append({
            "id": student["id"],
            "name": student["name"],
            "total": total,
            "percentage": percentage,
            "grade": grade,
            "status": status
        })

    return jsonify(result)


# Add student
@app.route("/api/students", methods=["POST"])
def add_student():
    data = request.get_json(silent=True) or {}

    name = data.get("name")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Student name is required"}), 400

    try:
        python = int(data["python"])
        english = int(data["english"])
        computer = int(data["computer"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Enter valid marks"}), 400

    if any(mark < 0 or mark > 100 for mark in [python, english, computer]):
        return jsonify({"error": "Marks must be between 0 and 100"}), 400

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO students (name, python, english, computer)
        VALUES (?, ?, ?, ?)
    """, (name.strip(), python, english, computer))

    conn.commit()
    conn.close()

    return jsonify({"message": "Student added successfully"}), 201


# Delete student
@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    conn = get_db_connection()

    cursor = conn.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({"message": "Student deleted successfully"})


# Start application
if __name__ == "__main__":
    create_table()
    app.run(debug=True)
