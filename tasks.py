import os
import sqlite3
import uuid
from contextlib import closing


class TaskManager:
    def __init__(self, path=None):
        self.path = path or os.environ.get("TASKS_DB", "tasks.db")
        self._run("""CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0)""")

    def _run(self, sql, params=()):
        with closing(sqlite3.connect(self.path)) as conn:
            with conn:  # commits on success
                cur = conn.execute(sql, params)
                return cur.fetchall(), cur.rowcount

    def _to_task(self, row):
        return {"id": row[0], "title": row[1], "completed": bool(row[2])}

    def get_all(self):
        rows, _ = self._run("SELECT id, title, completed FROM tasks ORDER BY rowid")
        return [self._to_task(r) for r in rows]

    def create(self, title):
        task = {"id": str(uuid.uuid4()), "title": title, "completed": False}
        self._run("INSERT INTO tasks (id, title) VALUES (?, ?)", (task["id"], title))
        return task

    def update(self, task_id, data):
        completed = data.get("completed")
        if completed is not None:
            completed = int(bool(completed))
        self._run(
            "UPDATE tasks SET title = COALESCE(?, title), "
            "completed = COALESCE(?, completed) WHERE id = ?",
            (data.get("title"), completed, task_id))
        rows, _ = self._run(
            "SELECT id, title, completed FROM tasks WHERE id = ?", (task_id,))
        return self._to_task(rows[0]) if rows else None

    def delete(self, task_id):
        _, count = self._run("DELETE FROM tasks WHERE id = ?", (task_id,))
        return count > 0