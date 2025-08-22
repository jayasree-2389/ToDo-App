from tasks import task

class TodoList:
    def __init__(self):
        self.tasks = []

    def add_task(self, title, descrp="", due_date=None, category=""):
        new_task = task(title, descrp, status="Not Completed", due_date=due_date, category=category)
        self.tasks.append(new_task)
       

    def remove_task(self, tsk_no):
        if 0 <= tsk_no < len(self.tasks):
           self.tasks.pop(tsk_no)
        else:
            print("Invalid task number.")

    def mark_task_done(self, tsk_no):
        if 0 <= tsk_no < len(self.tasks):
            self.tasks[tsk_no].mark_task_completed()
        else:
            print("Invalid task number.")

    def mark_task_incomplete(self, tsk_no):
        if 0 <= tsk_no < len(self.tasks):
            self.tasks[tsk_no].mark_task_incomplete()
        else:
            print("Invalid task number.")

    def show_tasks(self):
        if not self.tasks:
            print("No task is assigned yet.")
            return
        for idx, tsk in enumerate(self.tasks):
            print(f"{idx}: {tsk}")

    def upcoming_tasks(self):
        upcoming=[]
        for task in self.tasks:
            if task.due_date:
                upcoming.append(task)
        return upcoming