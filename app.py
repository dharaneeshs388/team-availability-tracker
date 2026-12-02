import sqlite3
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DB_NAME = "team.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS team_members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            is_available INTEGER NOT NULL DEFAULT 1
        )
    """)

    # Seed sample team members if table is empty
    cursor.execute("SELECT COUNT(*) FROM team_members")
    if cursor.fetchone()[0] == 0:
        sample_members = [
            ("Arjun Mehta", "Senior Developer", 1),
            ("Priya Nair", "UI/UX Designer", 0),
            ("Rohan Verma", "Project Manager", 1),
            ("Sneha Kapoor", "Marketing Lead", 0),
            ("Karthik Iyer", "QA Engineer", 1),
        ]
        cursor.executemany(
            "INSERT INTO team_members (name, role, is_available) VALUES (?, ?, ?)",
            sample_members,
        )

    conn.commit()
    conn.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/team", methods=["GET"])
def get_team():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, role, is_available FROM team_members ORDER BY id ASC")
    members = [
        {
            "id": row["id"],
            "name": row["name"],
            "role": row["role"],
            "is_available": bool(row["is_available"]),
        }
        for row in cursor.fetchall()
    ]
    conn.close()
    return jsonify(members)


@app.route("/api/team/<int:member_id>/toggle", methods=["POST"])
def toggle_availability(member_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT is_available FROM team_members WHERE id = ?", (member_id,))
    row = cursor.fetchone()
    if row is None:
        conn.close()
        return jsonify({"error": "Team member not found"}), 404

    new_status = 0 if row[0] else 1
    cursor.execute(
        "UPDATE team_members SET is_available = ? WHERE id = ?",
        (new_status, member_id),
    )
    conn.commit()
    conn.close()

    return jsonify({"id": member_id, "is_available": bool(new_status)})


@app.route("/api/team", methods=["POST"])
def add_member():
    data = request.get_json()
    name = data.get("name", "").strip()
    role = data.get("role", "").strip()

    if not name or not role:
        return jsonify({"error": "Name and role are required"}), 400

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO team_members (name, role, is_available) VALUES (?, ?, 1)",
        (name, role),
    )
    member_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return (
        jsonify({"id": member_id, "name": name, "role": role, "is_available": True}),
        201,
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
