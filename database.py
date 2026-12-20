
import sqlite3
from datetime import date, timedelta

DB_NAME = "tasks.db"


def get_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            category TEXT,
            priority TEXT DEFAULT 'Medium',
            due_date TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            completed_at TEXT
        )
    """)

    connection.commit()
    connection.close()


def add_task(title, description, category, priority, due_date):
    connection = get_connection()

    connection.execute("""
        INSERT INTO tasks
        (title, description, category, priority, due_date)
        VALUES (?, ?, ?, ?, ?)
    """, (title, description, category, priority, due_date))

    connection.commit()
    connection.close()


def get_all_tasks():
    connection = get_connection()

    tasks = connection.execute(
        "SELECT * FROM tasks ORDER BY id DESC"
    ).fetchall()

    connection.close()
    return tasks


def delete_task(task_id):
    connection = get_connection()

    connection.execute(
        "DELETE FROM tasks WHERE id = ?", (task_id,)
    )

    connection.commit()
    connection.close()


def update_task(task_id, title, description, category, priority, due_date):
    connection = get_connection()

    connection.execute("""
        UPDATE tasks
        SET title = ?, description = ?, category = ?,
            priority = ?, due_date = ?
        WHERE id = ?
    """, (title, description, category, priority, due_date, task_id))

    connection.commit()
    connection.close()


def complete_task(task_id):
    connection = get_connection()

    connection.execute("""
        UPDATE tasks
        SET status = 'Completed',
            completed_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (task_id,))

    connection.commit()
    connection.close()


def get_productivity_streak():
    connection = get_connection()

    dates = connection.execute("""
        SELECT DISTINCT DATE(completed_at) AS completed_date
        FROM tasks
        WHERE status = 'Completed'
        AND completed_at IS NOT NULL
        ORDER BY completed_date DESC
    """).fetchall()

    connection.close()

    completed_dates = {
        date.fromisoformat(row["completed_date"])
        for row in dates
    }

    current_date = date.today()

    if current_date not in completed_dates:
        current_date -= timedelta(days=1)

    streak = 0

    while current_date in completed_dates:
        streak += 1
        current_date -= timedelta(days=1)

    return streak
