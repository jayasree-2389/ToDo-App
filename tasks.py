# model.py
# Task Model

class Task:
    def __init__(self, task_no, title, description, category, due_date, status="not-completed"):
        self.task_no = task_no
        self.title = title
        self.description = description
        self.category = category
        self.due_date = due_date
        self.status = status

    def __str__(self):
        return (f"Task No: {self.task_no}\n"
                f"Title: {self.title}\n"
                f"Description: {self.description}\n"
                f"Category: {self.category}\n"
                f"Due Date: {self.due_date}\n"
                f"Status: {self.status}\n")