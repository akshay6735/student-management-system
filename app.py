from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import re

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)


DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "Sql@12345",
    "database": "student_management",
}


def get_db_connection():
    print("DB_CONFIG:", DB_CONFIG)
    return mysql.connector.connect(**DB_CONFIG)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[0-9+\-\s]{7,15}$")


def validate_student_payload(data, partial=False):
    """
    Returns (cleaned_data, error_message).
    If partial=True, missing fields are allowed (used for PUT where the
    frontend might only send changed fields) but whatever IS present
    must still be valid.
    """
    errors = []
    cleaned = {}

    fields = ["full_name", "email", "phone", "course"]
    for field in fields:
        value = data.get(field)
        if value is None or str(value).strip() == "":
            if not partial:
                errors.append(f"'{field}' is required")
            continue
        cleaned[field] = str(value).strip()

    if "full_name" in cleaned and len(cleaned["full_name"]) < 2:
        errors.append("'full_name' must be at least 2 characters")

    if "email" in cleaned and not EMAIL_RE.match(cleaned["email"]):
        errors.append("'email' is not a valid email address")

    if "phone" in cleaned and not PHONE_RE.match(cleaned["phone"]):
        errors.append("'phone' must be 7-15 digits (may include +, -, spaces)")

    if "course" in cleaned and len(cleaned["course"]) < 2:
        errors.append("'course' must be at least 2 characters")

    if errors:
        return None, "; ".join(errors)
    return cleaned, None


def row_to_dict(cursor, row):
    columns = [col[0] for col in cursor.description]
    return dict(zip(columns, row))


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/students", methods=["GET"])
def get_students():
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, full_name, email, phone, course, enrolled_on "
            "FROM students ORDER BY id DESC"
        )
        rows = cursor.fetchall()
        students = [row_to_dict(cursor, r) for r in rows]
        for s in students:
            if s.get("enrolled_on") is not None:
                s["enrolled_on"] = str(s["enrolled_on"])
        return jsonify({"success": True, "data": students}), 200
    except Error as e:
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


@app.route("/api/students/search", methods=["GET"])
def search_students():
    query = request.args.get("q", "").strip()
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        like = f"%{query}%"
        cursor.execute(
            "SELECT id, full_name, email, phone, course, enrolled_on "
            "FROM students WHERE full_name LIKE %s OR course LIKE %s "
            "ORDER BY id DESC",
            (like, like),
        )
        rows = cursor.fetchall()
        students = [row_to_dict(cursor, r) for r in rows]
        for s in students:
            if s.get("enrolled_on") is not None:
                s["enrolled_on"] = str(s["enrolled_on"])
        return jsonify({"success": True, "data": students}), 200
    except Error as e:
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


@app.route("/api/students", methods=["POST"])
def add_student():
    data = request.get_json(silent=True) or {}
    cleaned, error = validate_student_payload(data, partial=False)
    if error:
        return jsonify({"success": False, "error": error}), 400

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO students (full_name, email, phone, course) "
            "VALUES (%s, %s, %s, %s)",
            (cleaned["full_name"], cleaned["email"], cleaned["phone"], cleaned["course"]),
        )
        conn.commit()
        new_id = cursor.lastrowid

        cursor.execute(
            "SELECT id, full_name, email, phone, course, enrolled_on "
            "FROM students WHERE id = %s",
            (new_id,),
        )
        row = cursor.fetchone()
        student = row_to_dict(cursor, row)
        student["enrolled_on"] = str(student["enrolled_on"])
        return jsonify({"success": True, "data": student}), 201

    except mysql.connector.IntegrityError:
        return jsonify({"success": False, "error": "A student with this email already exists"}), 409
    except Error as e:
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


@app.route("/api/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    data = request.get_json(silent=True) or {}
    cleaned, error = validate_student_payload(data, partial=True)
    if error:
        return jsonify({"success": False, "error": error}), 400
    if not cleaned:
        return jsonify({"success": False, "error": "No valid fields provided to update"}), 400

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Confirm the record exists first, so we can return 404 cleanly
        cursor.execute("SELECT id FROM students WHERE id = %s", (student_id,))
        if cursor.fetchone() is None:
            return jsonify({"success": False, "error": f"Student with id {student_id} not found"}), 404

        set_clause = ", ".join(f"{field} = %s" for field in cleaned.keys())
        values = list(cleaned.values()) + [student_id]
        cursor.execute(f"UPDATE students SET {set_clause} WHERE id = %s", values)
        conn.commit()

        cursor.execute(
            "SELECT id, full_name, email, phone, course, enrolled_on "
            "FROM students WHERE id = %s",
            (student_id,),
        )
        row = cursor.fetchone()
        student = row_to_dict(cursor, row)
        student["enrolled_on"] = str(student["enrolled_on"])
        return jsonify({"success": True, "data": student}), 200

    except mysql.connector.IntegrityError:
        return jsonify({"success": False, "error": "A student with this email already exists"}), 409
    except Error as e:
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM students WHERE id = %s", (student_id,))
        if cursor.fetchone() is None:
            return jsonify({"success": False, "error": f"Student with id {student_id} not found"}), 404

        cursor.execute("DELETE FROM students WHERE id = %s", (student_id,))
        conn.commit()
        return jsonify({"success": True, "message": f"Student {student_id} deleted"}), 200

    except Error as e:
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    app.run(debug=True, port=5000)
