
from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = "students.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()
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


def calculate_result(student):
    total = student["python"] + student["english"] + student["computer"]
    percentage = total / 3

    if min(student["python"], student["english"], student["computer"]) < 33:
        grade = "F"
        status = "FAIL"
    elif percentage >= 90:
        grade = "A+"
        status = "PASS"
    elif percentage >= 80:
        grade = "A"
        status = "PASS"
    elif percentage >= 70:
        grade = "B"
        status = "PASS"
    elif percentage >= 60:
        grade = "C"
        status = "PASS"
    elif percentage >= 45:
        grade = "D"
        status = "PASS"
    else:
        grade = "E"
        status = "PASS"

    return {
        "total": total,
        "percentage": round(percentage, 2),
        "grade": grade,
        "status": status
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/students", methods=["GET"])
def get_students():
    conn = get_db()
    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()
    conn.close()

    result = []

    for student in students:
        data = dict(student)
        data.update(calculate_result(data))
        result.append(data)

    return jsonify(result)


@app.route("/api/students", methods=["POST"])
def add_student():
    data = request.get_json()

    name = str(data.get("name", "")).strip()

    if not name:
        return jsonify({"error": "Student name is required"}), 400

    try:
        python = int(data["python"])
        english = int(data["english"])
        computer = int(data["computer"])
    except (ValueError, TypeError, KeyError):
        return jsonify({"error": "Enter valid marks"}), 400

    if any(mark < 0 or mark > 100 for mark in [python, english, computer]):
        return jsonify({"error": "Marks must be between 0 and 100"}), 400

    conn = get_db()
    conn.execute(
        """
        INSERT INTO students (name, python, english, computer)
        VALUES (?, ?, ?, ?)
        """,
        (name, python, english, computer)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Student added successfully"}), 201


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    conn = get_db()

    cursor = conn.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({"message": "Student deleted successfully"})


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
