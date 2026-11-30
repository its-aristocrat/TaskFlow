from datetime import datetime
from pathlib import Path
import os, sqlite3
from flask import Flask, jsonify, render_template, request, g

BASE = Path(__file__).resolve().parent
DATABASE = Path(os.environ.get("TASKFLOW_DATABASE", BASE / "taskflow.db"))
app = Flask(__name__)
STATUSES = {"todo", "in_progress", "done"}
PRIORITIES = {"low", "medium", "high"}

def get_db():
    if "db" not in g:
        DATABASE.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None: db.close()

def init_db():
    db = sqlite3.connect(DATABASE)
    db.execute("""CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'todo' CHECK(status IN ('todo','in_progress','done')),
        priority TEXT NOT NULL DEFAULT 'medium' CHECK(priority IN ('low','medium','high')),
        due_date TEXT,
        created_at TEXT NOT NULL
    )""")
    db.commit()
    db.close()

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/api/tasks")
def list_tasks():
    status = request.args.get("status", "all")
    search = request.args.get("search", "").strip()
    sql, params = "SELECT * FROM tasks WHERE 1=1", []
    if status in STATUSES:
        sql += " AND status = ?"; params.append(status)
    if search:
        sql += " AND (title LIKE ? OR description LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    sql += """ ORDER BY CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END,
               CASE WHEN due_date IS NULL OR due_date='' THEN 1 ELSE 0 END, due_date, id DESC"""
    return jsonify([dict(r) for r in get_db().execute(sql, params).fetchall()])

@app.get("/api/stats")
def stats():
    counts = {s: 0 for s in STATUSES}
    for row in get_db().execute("SELECT status, COUNT(*) n FROM tasks GROUP BY status"):
        counts[row["status"]] = row["n"]
    counts["total"] = sum(counts.values())
    return jsonify(counts)

@app.post("/api/tasks")
def create_task():
    d = request.get_json(silent=True) or {}
    title = str(d.get("title", "")).strip()
    description = str(d.get("description", "")).strip()
    status, priority, due = d.get("status", "todo"), d.get("priority", "medium"), d.get("due_date") or None
    if not title: return jsonify(error="Название задачи обязательно."), 400
    if len(title) > 120 or len(description) > 2000: return jsonify(error="Слишком длинное название или описание."), 400
    if status not in STATUSES or priority not in PRIORITIES: return jsonify(error="Некорректный статус или приоритет."), 400
    if due:
        try: datetime.strptime(due, "%Y-%m-%d")
        except ValueError: return jsonify(error="Некорректная дата."), 400
    db = get_db()
    cur = db.execute("INSERT INTO tasks(title,description,status,priority,due_date,created_at) VALUES(?,?,?,?,?,?)",
        (title, description, status, priority, due, datetime.now().isoformat(timespec="seconds")))
    db.commit()
    return jsonify(dict(db.execute("SELECT * FROM tasks WHERE id=?", (cur.lastrowid,)).fetchone())), 201

@app.patch("/api/tasks/<int:task_id>")
def update_task(task_id):
    d = request.get_json(silent=True) or {}
    allowed = {"title", "description", "status", "priority", "due_date"}
    updates = {k: d[k] for k in allowed if k in d}
    if not updates: return jsonify(error="Нет данных для обновления."), 400
    if "title" in updates:
        updates["title"] = str(updates["title"]).strip()
        if not updates["title"] or len(updates["title"]) > 120: return jsonify(error="Название должно содержать 1–120 символов."), 400
    if "description" in updates and len(str(updates["description"])) > 2000: return jsonify(error="Описание слишком длинное."), 400
    if "status" in updates and updates["status"] not in STATUSES: return jsonify(error="Некорректный статус."), 400
    if "priority" in updates and updates["priority"] not in PRIORITIES: return jsonify(error="Некорректный приоритет."), 400
    if "due_date" in updates:
        updates["due_date"] = updates["due_date"] or None
        if updates["due_date"]:
            try: datetime.strptime(updates["due_date"], "%Y-%m-%d")
            except ValueError: return jsonify(error="Некорректная дата."), 400
    db = get_db()
    if not db.execute("SELECT id FROM tasks WHERE id=?", (task_id,)).fetchone(): return jsonify(error="Задача не найдена."), 404
    db.execute("UPDATE tasks SET " + ", ".join(f"{k}=?" for k in updates) + " WHERE id=?",
               (*updates.values(), task_id))
    db.commit()
    return jsonify(dict(db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()))

@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    db = get_db()
    cur = db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    db.commit()
    if not cur.rowcount: return jsonify(error="Задача не найдена."), 404
    return jsonify(message="Задача удалена.")

init_db()
if __name__ == "__main__":
    app.run(debug=True)
