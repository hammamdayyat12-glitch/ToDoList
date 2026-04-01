from flask import Flask, render_template, redirect, request, url_for, jsonify
import psycopg2
import psycopg2.extras

app = Flask(__name__)

# --- Database connection ---
def get_db():
    conn = psycopg2.connect(
        host="localhost",
        database="todo_app",
        user="postgres",
        password="password"  
    )
    return conn


# Route 1: Show all tasks
@app.route("/")
def index():
    conn = get_db()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute("SELECT * FROM tasks ORDER BY id ASC;")
    tasks = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("index.html", tasks=tasks)


# Route 2: Add a task
@app.route("/add_task", methods=["POST"])
def add_task():
    new_task = request.form.get("newTask", "").strip()
    if new_task:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO tasks (text) VALUES (%s);", (new_task,))
        conn.commit()
        cur.close()
        conn.close()
    return redirect(url_for("index"))


# Route 3: Delete a task
@app.route("/delete/<int:task_id>", methods=["DELETE"])
def delete(task_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id = %s;", (task_id,))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"success": True}), 200


# Route 4: Edit a task
@app.route("/edit/<int:task_id>", methods=["PUT"])
def edit(task_id):
    data = request.get_json()
    if not data or not data.get("task", "").strip():
        return jsonify({"error": "No task text provided"}), 400

    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE tasks SET text = %s WHERE id = %s;", (data["task"].strip(), task_id))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"success": True}), 200


if __name__ == "__main__":
    app.run(debug=True)