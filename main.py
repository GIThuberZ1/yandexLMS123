import os
import sqlite3
import sys

from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


DB_FILE = os.path.join(os.path.dirname(__file__), "main.db")


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ежедневник")
        self.resize(400, 350)

        self.text = QLineEdit()
        self.text.setPlaceholderText("Введите задачу")
        self.tasks = QListWidget()

        self.add_button = QPushButton("Добавить")
        self.edit_button = QPushButton("Изменить")
        self.delete_button = QPushButton("Удалить")
        self.done_button = QPushButton("Выполнено")

        buttons = QHBoxLayout()
        buttons.addWidget(self.add_button)
        buttons.addWidget(self.edit_button)
        buttons.addWidget(self.delete_button)
        buttons.addWidget(self.done_button)

        layout = QVBoxLayout(self)
        layout.addWidget(self.text)
        layout.addWidget(self.tasks)
        layout.addLayout(buttons)

        self.create_database()
        self.load_tasks()

        self.add_button.clicked.connect(self.add_task)
        self.edit_button.clicked.connect(self.edit_task)
        self.delete_button.clicked.connect(self.delete_task)
        self.done_button.clicked.connect(self.mark_done)
        self.tasks.itemClicked.connect(self.select_task)

    def create_database(self):
        with sqlite3.connect(DB_FILE) as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS tasks "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "title TEXT NOT NULL, completed INTEGER DEFAULT 0)"
            )

    def load_tasks(self):
        self.tasks.clear()
        with sqlite3.connect(DB_FILE) as connection:
            rows = connection.execute(
                "SELECT id, title, completed FROM tasks ORDER BY id"
            ).fetchall()

        for task_id, title, completed in rows:
            item = QListWidgetItem()
            item.setData(32, task_id)
            item.setData(33, completed)
            item.setText(("✓ " if completed else "□ ") + title)
            self.tasks.addItem(item)

    def select_task(self, item):
        self.text.setText(item.text()[2:])

    def add_task(self):
        title = self.text.text().strip()
        if not title:
            return

        with sqlite3.connect(DB_FILE) as connection:
            connection.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
        self.text.clear()
        self.load_tasks()

    def edit_task(self):
        item = self.tasks.currentItem()
        title = self.text.text().strip()
        if item is None or not title:
            return

        with sqlite3.connect(DB_FILE) as connection:
            connection.execute(
                "UPDATE tasks SET title = ? WHERE id = ?",
                (title, item.data(32)),
            )
        self.text.clear()
        self.load_tasks()

    def delete_task(self):
        item = self.tasks.currentItem()
        if item is None:
            return

        with sqlite3.connect(DB_FILE) as connection:
            connection.execute("DELETE FROM tasks WHERE id = ?", (item.data(32),))
        self.text.clear()
        self.load_tasks()

    def mark_done(self):
        item = self.tasks.currentItem()
        if item is None:
            return

        completed = 0 if item.data(33) else 1
        with sqlite3.connect(DB_FILE) as connection:
            connection.execute(
                "UPDATE tasks SET completed = ? WHERE id = ?",
                (completed, item.data(32)),
            )
        self.load_tasks()


app = QApplication(sys.argv)
window = Window()
window.show()
sys.exit(app.exec())
