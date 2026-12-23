import os
import psycopg
from functools import wraps
from flask import Flask, request, redirect, url_for, render_template_string, session

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "kobla-super-secret-session-key")

APP_USER = os.getenv("APP_USER", "kobla")
APP_PASS = os.getenv("APP_PASS", "KoblaAdmin2026")

def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "172.17.0.1"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "devdb"),
        user=os.getenv("DB_USER", "kobla"),
        password=os.getenv("DB_PASS", "MyStrongDbPass123"),
        connect_timeout=5
    )

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

LOGIN_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Sign In - Kobla's Tasks</title>
    <style>
        body { font-family: Arial, sans-serif; background: #2c3e50; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .card { background: white; padding: 30px; border-radius: 10px; width: 100%; max-width: 340px; box-shadow: 0 4px 15px rgba(0,0,0,0.2); }
        h2 { margin-top: 0; color: #2c3e50; text-align: center; }
        input { width: 100%; padding: 12px; margin: 8px 0 16px; border: 1px solid #ccc; border-radius: 6px; box-sizing: border-box; font-size: 15px; }
        button { width: 100%; padding: 12px; background: #27ae60; color: white; border: none; border-radius: 6px; font-size: 16px; font-weight: bold; cursor: pointer; }
        .err { color: #c0392b; text-align: center; margin-bottom: 12px; font-size: 14px; }
    </style>
</head>
<body>
    <div class="card">
        <h2>Kobla's Server Login</h2>
        {% if error %}<div class="err">{{ error }}</div>{% endif %}
        <form method="POST">
            <input type="text" name="username" placeholder="Username" required autofocus>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Sign In</button>
        </form>
    </div>
</body>
</html>
"""

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Kobla's Task Manager v4.0</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 650px; margin: 30px auto; padding: 0 15px; background: #f4f6f8; }
        .header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
        h1 { color: #2c3e50; margin: 0; font-size: 24px; }
        .btn-logout { background: #7f8c8d; padding: 8px 14px; font-size: 14px; border-radius: 6px; color: white; text-decoration: none; }
        .stats { display: flex; justify-content: space-around; background: #2c3e50; color: white; padding: 12px; border-radius: 8px; margin-bottom: 16px; font-size: 14px; }
        form.bar { display: flex; gap: 8px; margin-bottom: 14px; flex-wrap: wrap; }
        input[type="text"] { flex: 1; min-width: 180px; padding: 11px; font-size: 15px; border: 1px solid #ccc; border-radius: 6px; }
        select { padding: 11px; font-size: 15px; border: 1px solid #ccc; border-radius: 6px; background: white; }
        button { padding: 10px 15px; font-size: 14px; border: none; border-radius: 6px; cursor: pointer; color: white; }
        .btn-add { background: #27ae60; font-weight: bold; }
        .btn-filter { background: #34495e; }
        .btn-reset { background: #95a5a6; text-decoration: none; padding: 10px 14px; border-radius: 6px; color: white; font-size: 14px; display: inline-flex; align-items: center; }
        .btn-done { background: #2980b9; }
        .btn-del { background: #c0392b; }
        .task { background: white; padding: 14px; margin-bottom: 10px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        .done-text { text-decoration: line-through; color: #888; }
        .badge { padding: 3px 8px; border-radius: 12px; font-size: 12px; font-weight: bold; color: white; margin-left: 6px; }
        .High { background: #e74c3c; }
        .Medium { background: #f39c12; }
        .Low { background: #7f8c8d; }
        .actions { display: flex; gap: 8px; }
        .empty { text-align: center; color: #7f8c8d; padding: 20px; background: white; border-radius: 8px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Kobla's Enterprise Tasks v4.0</h1>
        <a href="/logout" class="btn-logout">Logout</a>
    </div>
    <div class="stats">
        <span>Total: <strong>{{ total }}</strong></span>
        <span>Pending: <strong>{{ pending }}</strong></span>
        <span>Completed: <strong>{{ completed }}</strong></span>
    </div>

    <!-- Add New Task Form -->
    <form class="bar" action="/add" method="POST">
        <input type="text" name="title" placeholder="Enter a new IT task..." required>
        <select name="priority">
            <option value="High">High Priority</option>
            <option value="Medium" selected>Medium Priority</option>
            <option value="Low">Low Priority</option>
        </select>
        <button class="btn-add" type="submit">Add</button>
    </form>

    <!-- Search & Filter Bar -->
    <form class="bar" action="/" method="GET">
        <input type="text" name="q" value="{{ search_q }}" placeholder="Search tasks...">
        <select name="priority">
            <option value="All" {{ 'selected' if filter_p == 'All' else '' }}>All Priorities</option>
            <option value="High" {{ 'selected' if filter_p == 'High' else '' }}>High Only</option>
            <option value="Medium" {{ 'selected' if filter_p == 'Medium' else '' }}>Medium Only</option>
            <option value="Low" {{ 'selected' if filter_p == 'Low' else '' }}>Low Only</option>
        </select>
        <button class="btn-filter" type="submit">Filter</button>
        {% if search_q or filter_p != 'All' %}
        <a href="/" class="btn-reset">Reset</a>
        {% endif %}
    </form>

    {% if tasks %}
        {% for task in tasks %}
        <div class="task">
            <div>
                <span class="{{ 'done-text' if task[2] else '' }}">
                    <strong>#{{ task[0] }}</strong> - {{ task[1] }}
                </span>
                <span class="badge {{ task[3] }}">{{ task[3] }}</span>
            </div>
            <div class="actions">
                {% if not task[2] %}<a href="/done/{{ task[0] }}"><button class="btn-done">Done</button></a>{% endif %}
                <a href="/delete/{{ task[0] }}"><button class="btn-del">Delete</button></a>
            </div>
        </div>
        {% endfor %}
    {% else %}
        <div class="empty">No matching tasks found.</div>
    {% endif %}
</body>
</html>
"""

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        if request.form.get("username") == APP_USER and request.form.get("password") == APP_PASS:
            session["logged_in"] = True
            return redirect(url_for("index"))
        error = "Invalid username or password."
    return render_template_string(LOGIN_PAGE, error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
@login_required
def index():
    search_q = request.args.get("q", "").strip()
    filter_p = request.args.get("priority", "All")

    query = "SELECT id, title, completed, COALESCE(priority, 'Medium') FROM tasks WHERE 1=1"
    params = []

    if search_q:
        query += " AND title ILIKE %s"
        params.append(f"%{search_q}%")
    if filter_p in ("High", "Medium", "Low"):
        query += " AND COALESCE(priority, 'Medium') = %s"
        params.append(filter_p)

    query += " ORDER BY completed ASC, id DESC;"

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            tasks = cur.fetchall()

    total = len(tasks)
    completed = sum(1 for t in tasks if t[2])
    pending = total - completed
    return render_template_string(HTML_PAGE, tasks=tasks, total=total, pending=pending, completed=completed, search_q=search_q, filter_p=filter_p)

@app.route("/add", methods=["POST"])
@login_required
def add_task():
    title = request.form.get("title", "").strip()
    priority = request.form.get("priority", "Medium")
    if title:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO tasks (title, completed, priority) VALUES (%s, FALSE, %s);", (title, priority))
    return redirect(url_for("index"))

@app.route("/done/<int:task_id>")
@login_required
def mark_done(task_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE tasks SET completed = TRUE WHERE id = %s;", (task_id,))
    return redirect(url_for("index"))

@app.route("/delete/<int:task_id>")
@login_required
def delete_task(task_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM tasks WHERE id = %s;", (task_id,))
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
