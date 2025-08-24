# dao.py
# DAO with MySQL backend and fallback in-memory implementation

from tasks import Task
try:
    from database import get_connection
    DATABASE_AVAILABLE = True
except ImportError:
    DATABASE_AVAILABLE = False
    print("Warning: Database connection not available. Using in-memory storage.")

class TaskDAO:
    def __init__(self):
        if not DATABASE_AVAILABLE:
            self.tasks = []
            self.counter = 1
    
    def _resequence_task_numbers(self):
        """Helper method to resequence task numbers in-memory after removal"""
        if hasattr(self, 'tasks'):
            # Sort tasks by current task_no to maintain order
            self.tasks.sort(key=lambda x: x.task_no)
            
            # Reassign sequential task numbers starting from 1
            for i, task in enumerate(self.tasks, 1):
                task.task_no = i
            
            # Update counter to next available number
            self.counter = len(self.tasks) + 1
    
    def add_task(self, title, description, category, due_date):
        if DATABASE_AVAILABLE:
            try:
                conn, db_type = get_connection()
                cursor = conn.cursor()
                sql = "INSERT INTO tasks (title, description, category, due_date) VALUES (?, ?, ?, ?)" if db_type == "sqlite" else "INSERT INTO tasks (title, description, category, due_date) VALUES (%s, %s, %s, %s)"
                cursor.execute(sql, (title, description, category, due_date))
                conn.commit()
                task_no = cursor.lastrowid
                cursor.close()
                conn.close()
                return Task(task_no, title, description, category, due_date)
            except Exception as e:
                print(f"Database error: {e}. Falling back to in-memory storage.")
                if not hasattr(self, 'tasks'):
                    self.tasks = []
                    self.counter = 1
                task = Task(self.counter, title, description, category, due_date)
                self.tasks.append(task)
                self.counter += 1
                return task
        else:
            task = Task(self.counter, title, description, category, due_date)
            self.tasks.append(task)
            self.counter += 1
            return task

    def remove_task(self, task_no):
        if DATABASE_AVAILABLE:
            try:
                conn, db_type = get_connection()
                cursor = conn.cursor()
                
                # First check if the task exists
                check_sql = "SELECT COUNT(*) FROM tasks WHERE task_no = ?" if db_type == "sqlite" else "SELECT COUNT(*) FROM tasks WHERE task_no = %s"
                cursor.execute(check_sql, (task_no,))
                if cursor.fetchone()[0] == 0:
                    cursor.close()
                    conn.close()
                    return False
                
                # Delete the task
                delete_sql = "DELETE FROM tasks WHERE task_no = ?" if db_type == "sqlite" else "DELETE FROM tasks WHERE task_no = %s"
                cursor.execute(delete_sql, (task_no,))
                conn.commit()
                
                # Resequence task numbers for all tasks with task_no > deleted task_no
                update_sql = "UPDATE tasks SET task_no = task_no - 1 WHERE task_no > ?" if db_type == "sqlite" else "UPDATE tasks SET task_no = task_no - 1 WHERE task_no > %s"
                cursor.execute(update_sql, (task_no,))
                conn.commit()
                
                cursor.close()
                conn.close()
                return True
            except Exception as e:
                print(f"Database error: {e}. Falling back to in-memory storage.")
                # Fallback to in-memory
                if hasattr(self, 'tasks'):
                    removed_task = None
                    for task in self.tasks:
                        if task.task_no == task_no:
                            removed_task = task
                            break
                    
                    if removed_task:
                        self.tasks.remove(removed_task)
                        self._resequence_task_numbers()
                        return True
                return False
        else:
            # In-memory implementation
            removed_task = None
            for task in self.tasks:
                if task.task_no == task_no:
                    removed_task = task
                    break
            
            if removed_task:
                self.tasks.remove(removed_task)
                self._resequence_task_numbers()
                return True
            return False

    def update_status(self, task_no, status):
        if DATABASE_AVAILABLE:
            try:
                conn, db_type = get_connection()
                cursor = conn.cursor()
                update_sql = "UPDATE tasks SET status=? WHERE task_no=?" if db_type == "sqlite" else "UPDATE tasks SET status=%s WHERE task_no=%s"
                cursor.execute(update_sql, (status, task_no))
                conn.commit()
                updated = cursor.rowcount
                cursor.close()
                conn.close()
                return updated > 0
            except Exception as e:
                print(f"Database error: {e}. Falling back to in-memory storage.")
                # Fallback to in-memory
                if hasattr(self, 'tasks'):
                    for task in self.tasks:
                        if task.task_no == task_no:
                            task.status = status
                            return True
                return False
        else:
            for task in self.tasks:
                if task.task_no == task_no:
                    task.status = status
                    return True
            return False

    def get_all_tasks(self):
        if DATABASE_AVAILABLE:
            try:
                conn, db_type = get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM tasks ORDER BY task_no")
                rows = cursor.fetchall()
                cursor.close()
                conn.close()
                
                # Convert rows to Task objects
                tasks = []
                for row in rows:
                    if db_type == "sqlite":
                        # SQLite with row_factory returns Row objects
                        tasks.append(Task(row['task_no'], row['title'], row['description'], 
                                        row['category'], row['due_date'], row['status']))
                    else:
                        # MySQL returns tuples
                        tasks.append(Task(row[0], row[1], row[2], row[3], row[4], row[5]))
                return tasks
            except Exception as e:
                print(f"Database error: {e}. Falling back to in-memory storage.")
                return getattr(self, 'tasks', [])
        else:
            return getattr(self, 'tasks', [])

    def search_task(self, keyword):
        if DATABASE_AVAILABLE:
            try:
                conn, db_type = get_connection()
                cursor = conn.cursor()
                search_sql = "SELECT * FROM tasks WHERE task_no=? OR title LIKE ?" if db_type == "sqlite" else "SELECT * FROM tasks WHERE task_no=%s OR title LIKE %s"
                cursor.execute(search_sql, (keyword, "%" + keyword + "%"))
                rows = cursor.fetchall()
                cursor.close()
                conn.close()
                
                # Convert rows to Task objects
                tasks = []
                for row in rows:
                    if db_type == "sqlite":
                        tasks.append(Task(row['task_no'], row['title'], row['description'], 
                                        row['category'], row['due_date'], row['status']))
                    else:
                        tasks.append(Task(row[0], row[1], row[2], row[3], row[4], row[5]))
                return tasks
            except Exception as e:
                print(f"Database error: {e}. Falling back to in-memory storage.")
                # Fallback to in-memory
                results = []
                if hasattr(self, 'tasks'):
                    for task in self.tasks:
                        if str(task.task_no) == str(keyword) or keyword.lower() in task.title.lower():
                            results.append(task)
                return results
        else:
            results = []
            if hasattr(self, 'tasks'):
                for task in self.tasks:
                    if str(task.task_no) == str(keyword) or keyword.lower() in task.title.lower():
                        results.append(task)
            return results
    
    def upcoming_tasks(self):
        if DATABASE_AVAILABLE:
            try:
                conn, db_type = get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM tasks WHERE due_date IS NOT NULL AND due_date != ''")
                rows = cursor.fetchall()
                cursor.close()
                conn.close()
                
                # Convert rows to Task objects
                tasks = []
                for row in rows:
                    if db_type == "sqlite":
                        tasks.append(Task(row['task_no'], row['title'], row['description'], 
                                        row['category'], row['due_date'], row['status']))
                    else:
                        tasks.append(Task(row[0], row[1], row[2], row[3], row[4], row[5]))
                return tasks
            except Exception as e:
                print(f"Database error: {e}. Falling back to in-memory storage.")
                upcoming = []
                if hasattr(self, 'tasks'):
                    for task in self.tasks:
                        if task.due_date:
                            upcoming.append(task)
                return upcoming
        else:
            upcoming = []
            if hasattr(self, 'tasks'):
                for task in self.tasks:
                    if task.due_date:
                        upcoming.append(task)
            return upcoming