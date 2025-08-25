from tasks import Task
from database import get_connection, create_tables

class TaskDAO:
    def __init__(self):
        try:
            conn = get_connection()
            create_tables(conn)
            conn.close()
            
        except Exception as e:
            print(f"Error initializing database: {e}")
            raise
    
    def add_task(self, title, description, category, due_date):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Handle empty due_date by converting to None (NULL in database)
            if due_date == '' or due_date is None or (isinstance(due_date, str) and due_date.strip() == ''):
                due_date = None
            
            sql = "INSERT INTO tasks (title, description, category, due_date) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (title, description, category, due_date))
            conn.commit()
            
            task_no = cursor.lastrowid
            cursor.close()
            conn.close()
            
            return Task(task_no, title, description, category, due_date)
            
        except Exception as e:
            print(f"Error adding task: {e}")
            raise

    def remove_task(self, task_no):
        """
        Remove a task from MySQL database and resequence ALL task numbers to be continuous
        """
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM tasks WHERE task_no = %s", (task_no,))
            if cursor.fetchone()[0] == 0:
                cursor.close()
                conn.close()
                return False
            cursor.execute("SELECT task_no, title, description, category, due_date, status FROM tasks WHERE task_no != %s ORDER BY task_no", (task_no,))
            remaining_tasks = cursor.fetchall()
            cursor.execute("DELETE FROM tasks")
            conn.commit()
            cursor.execute("ALTER TABLE tasks AUTO_INCREMENT = 1")
            conn.commit()
            if remaining_tasks:
                insert_query = "INSERT INTO tasks (title, description, category, due_date, status) VALUES (%s, %s, %s, %s, %s)"
                task_data = [(task[1], task[2], task[3], task[4], task[5]) for task in remaining_tasks]
                cursor.executemany(insert_query, task_data)
                conn.commit()
            
            cursor.close()
            conn.close()
            print(f"Task {task_no} removed and all tasks renumbered continuously (1, 2, 3...)")
            return True
            
        except Exception as e:
            print(f"Error removing task: {e}")
            return False

    def update_status(self, task_no, status):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            cursor.execute("UPDATE tasks SET status=%s WHERE task_no=%s", (status, task_no))
            conn.commit()
            updated = cursor.rowcount
            
            cursor.close()
            conn.close()
            return updated > 0
            
        except Exception as e:
            print(f"Error updating task status: {e}")
            return False

    def get_all_tasks(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT task_no, title, description, category, due_date, status FROM tasks ORDER BY task_no")
            rows = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            tasks = []
            for row in rows:
                tasks.append(Task(row[0], row[1], row[2], row[3], row[4], row[5]))
            
            return tasks
            
        except Exception as e:
            print(f"Error retrieving tasks: {e}")
            return []

    def search_task(self, keyword):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            try:
                task_no = int(keyword)
                sql = "SELECT task_no, title, description, category, due_date, status FROM tasks WHERE task_no=%s OR title LIKE %s"
                cursor.execute(sql, (task_no, "%" + keyword + "%"))
            except ValueError:
                sql = "SELECT task_no, title, description, category, due_date, status FROM tasks WHERE title LIKE %s"
                cursor.execute(sql, ("%" + keyword + "%",))
            
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            
            tasks = []
            for row in rows:
                tasks.append(Task(row[0], row[1], row[2], row[3], row[4], row[5]))
            
            return tasks
            
        except Exception as e:
            print(f"Error searching tasks: {e}")
            return []
    
    def upcoming_tasks(self):
        """
        Get all tasks that have valid due dates (not NULL and not empty)
        """
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Only get tasks with non-null and non-empty due dates
            cursor.execute("SELECT task_no, title, description, category, due_date, status FROM tasks WHERE due_date IS NOT NULL")
            rows = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            tasks = []
            for row in rows:
                # Additional check to skip empty date strings
                if row[4] is not None and str(row[4]).strip() != '':
                    tasks.append(Task(row[0], row[1], row[2], row[3], row[4], row[5]))
            
            return tasks
            
        except Exception as e:
            print(f"Error retrieving upcoming tasks: {e}")
            return []