from flask import Flask, request, jsonify
import sqlite3
import json
import datetime

app = Flask(__name__)
tasks_cache = {}
user_sessions = {}

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    conn = sqlite3.connect("tasks.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, email TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT, description TEXT, status TEXT, priority INTEGER, due_date TEXT, created_at TEXT)")
    c.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)", (data["username"], data["password"], data["email"]))
    conn.commit()
    user_id = c.lastrowid
    conn.close()
    user_sessions[data["username"]] = {"user_id": user_id, "logged_in": True}
    return jsonify({"user_id": user_id})

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    conn = sqlite3.connect("tasks.db")
    c = conn.cursor()
    c.execute("SELECT id, password FROM users WHERE username = ?", (data["username"],))
    row = c.fetchone()
    conn.close()
    if row and row[1] == data["password"]:
        user_sessions[data["username"]] = {"user_id": row[0], "logged_in": True}
        return jsonify({"message": "OK", "user_id": row[0]})
    return jsonify({"message": "Bad credentials"}), 401

@app.route("/tasks", methods=["GET", "POST", "PUT", "DELETE"])
def handle_tasks():
    username = request.headers.get("X-Username")
    if username not in user_sessions or not user_sessions[username]["logged_in"]:
        return jsonify({"error": "Not authenticated"}), 401
    user_id = user_sessions[username]["user_id"]

    if request.method == "GET":
        conn = sqlite3.connect("tasks.db")
        c = conn.cursor()
        status_filter = request.args.get("status", None)
        priority_filter = request.args.get("priority", None)
        sort_by = request.args.get("sort", "created_at")
        if status_filter and priority_filter:
            c.execute("SELECT * FROM tasks WHERE user_id = ? AND status = ? AND priority = ? ORDER BY " + sort_by, (user_id, status_filter, int(priority_filter)))
        elif status_filter:
            c.execute("SELECT * FROM tasks WHERE user_id = ? AND status = ? ORDER BY " + sort_by, (user_id, status_filter))
        elif priority_filter:
            c.execute("SELECT * FROM tasks WHERE user_id = ? AND priority = ? ORDER BY " + sort_by, (user_id, int(priority_filter)))
        else:
            c.execute("SELECT * FROM tasks WHERE user_id = ? ORDER BY " + sort_by, (user_id,))
        rows = c.fetchall()
        conn.close()
        tasks_cache[username] = rows
        result = []
        for row in rows:
            result.append({"id": row[0], "user_id": row[1], "title": row[2], "description": row[3], "status": row[4], "priority": row[5], "due_date": row[6], "created_at": row[7]})
        return jsonify(result)

    elif request.method == "POST":
        data = request.get_json()
        conn = sqlite3.connect("tasks.db")
        c = conn.cursor()
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO tasks (user_id, title, description, status, priority, due_date, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (user_id, data["title"], data.get("description", ""), "pending", data.get("priority", 3), data.get("due_date", ""), now))
        conn.commit()
        task_id = c.lastrowid
        conn.close()
        if username in tasks_cache:
            del tasks_cache[username]
        return jsonify({"task_id": task_id}), 201

    elif request.method == "PUT":
        data = request.get_json()
        conn = sqlite3.connect("tasks.db")
        c = conn.cursor()
        c.execute("SELECT * FROM tasks WHERE id = ? AND user_id = ?", (data["task_id"], user_id))
        if not c.fetchone():
            conn.close()
            return jsonify({"error": "Task not found"}), 404
        updates = []
        values = []
        for field in ["title", "description", "status", "priority", "due_date"]:
            if field in data:
                updates.append(field + " = ?")
                values.append(data[field])
        values.append(data["task_id"])
        c.execute("UPDATE tasks SET " + ", ".join(updates) + " WHERE id = ?", values)
        conn.commit()
        conn.close()
        if username in tasks_cache:
            del tasks_cache[username]
        return jsonify({"message": "Updated"})

    elif request.method == "DELETE":
        data = request.get_json()
        conn = sqlite3.connect("tasks.db")
        c = conn.cursor()
        c.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (data["task_id"], user_id))
        conn.commit()
        conn.close()
        if username in tasks_cache:
            del tasks_cache[username]
        return jsonify({"message": "Deleted"})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
