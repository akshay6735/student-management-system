import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",             
    "password": "yourpassword", 
    "database": "student_management",
}

sample_students = [
    ("Priya Sharma", "priya.sharma@example.com", "9876543210", "Python Full Stack"),
    ("Rahul Verma", "rahul.verma@example.com", "9876543211", "Data Science"),
    ("Ananya Iyer", "ananya.iyer@example.com", "9876543212", "Python Full Stack"),
    ("Karan Mehta", "karan.mehta@example.com", "9876543213", "Java Backend"),
    ("Sneha Reddy", "sneha.reddy@example.com", "9876543214", "Data Science"),
    ("Arjun Nair", "arjun.nair@example.com", "9876543215", "Java Backend"),
    ("Divya Pillai", "divya.pillai@example.com", "9876543216", "UI/UX Design"),
    ("Vikram Singh", "vikram.singh@example.com", "9876543217", "Python Full Stack"),
    ("Meera Joshi", "meera.joshi@example.com", "9876543218", "UI/UX Design"),
    ("Aditya Rao", "aditya.rao@example.com", "9876543219", "Data Science"),
]


def main():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    inserted = 0
    for name, email, phone, course in sample_students:
        try:
            cursor.execute(
                "INSERT INTO students (full_name, email, phone, course) "
                "VALUES (%s, %s, %s, %s)",
                (name, email, phone, course),
            )
            inserted += 1
        except mysql.connector.IntegrityError:
            # Email already exists (e.g. script run twice) — skip it
            print(f"Skipped (already exists): {email}")

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Done. Inserted {inserted} new student(s).")


if __name__ == "__main__":
    main()
