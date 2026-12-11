from flask import Flask, jsonify, request
import psycopg2
import os
import time

app = Flask(__name__)

def get_db():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        database=os.getenv("DB_NAME", "students"),
        user=os.getenv("DB_USER", "admin"),
        password=os.environ["DB_PASSWORD"]
    )

def initialize_db():
    for attempt in range(30):
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL
                )
            """)
            conn.commit()
            cur.close()
            conn.close()
            print("Database connected successfully!")
            return
        except Exception as e:
            print(f"Waiting for database: {e}")
            time.sleep(2)
    raise RuntimeError("Database connection failed")

@app.route("/api/students", methods=["GET"])
def get_students():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM students ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([{"id": r[0], "name": r[1]} for r in rows])

@app.route("/api/students", methods=["POST"])
def add_student():
    name = request.json.get("name")
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO students (name) VALUES (%s) RETURNING id",
        (name,)
    )
    student_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"id": student_id, "name": name}), 201

if __name__ == "__main__":
    initialize_db()
    app.run(host="0.0.0.0", port=5000)
