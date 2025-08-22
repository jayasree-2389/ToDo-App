"""
Data Access Object (DAO) Pattern Implementation
Handles all database operations for Task entities
Separates data access logic from business logic
"""
from typing import Optional, List
import mysql.connector
from mysql.connector import Error, MySQLConnection
from tasks import task
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_db_connection() -> Optional[MySQLConnection]:
    """Get database connection using environment variables"""
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', 'Jsree@2348'),
            database=os.getenv('DB_NAME', 'todo_app'),
            port=int(os.getenv('DB_PORT', 3306)),
            autocommit=True
        )
        return connection
    except Error as e:
        print(f"❌ Database connection error: {e}")
        return None

class TaskDAO:
    """
    Data Access Object for Task operations
    Implements all CRUD operations for tasks in the database
    Follows DAO design pattern principles
    """
    
    def __init__(self):
        self.connection: Optional[MySQLConnection] = get_db_connection()
        if not self.connection:
            raise Exception("Failed to establish database connection")
        # Ensure type checker understands connection is not None after this point
        assert self.connection is not None
    
    def create_task(self, task_obj):
        """
        Inserts a new task into the database
        
        Args:
            task_obj (task): Task object to be inserted
            
        Returns:
            int: ID of created task if successful, None otherwise
        """
        try:
            # Ensure connection is still valid
            if not self.connection or not self.connection.is_connected():
                self.connection = get_db_connection()
                if not self.connection:
                    raise Exception("Cannot reconnect to database")
            
            cursor = self.connection.cursor()
            
            # Handle datetime conversion
            due_date_str = None
            if task_obj.due_date:
                if isinstance(task_obj.due_date, datetime):
                    due_date_str = task_obj.due_date.strftime('%Y-%m-%d %H:%M:%S')
                else:
                    due_date_str = task_obj.due_date
            
            query = """
                INSERT INTO tasks (title, description, category, status, due_date, priority)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            values = (
                task_obj.title,
                task_obj.description,
                task_obj.category,
                task_obj.status,
                due_date_str,
                getattr(task_obj, 'priority', 'medium')  # Default priority if not set
            )
            
            cursor.execute(query, values)
            task_id = cursor.lastrowid
            cursor.close()
            
            print(f"✅ Task '{task_obj.title}' added to database with ID: {task_id}")
            return task_id
            
        except Error as e:
            print(f"❌ Error creating task in database: {e}")
            return None
        except Exception as e:
            print(f"❌ Unexpected error creating task: {e}")
            return None
    
    def get_all_tasks(self):
        """
        Retrieves all tasks from the database
        
        Returns:
            list: List of task objects
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM tasks ORDER BY created_at DESC")
            rows = cursor.fetchall()
            cursor.close()
            
            tasks = []
            for row in rows:
                task_obj = self._create_task_from_row(row)
                tasks.append(task_obj)
            
            return tasks
            
        except Error as e:
            print(f"❌ Error fetching tasks from database: {e}")
            return []
        except Exception as e:
            print(f"❌ Unexpected error fetching tasks: {e}")
            return []
    
    def get_task_by_id(self, task_id):
        """
        Retrieves a specific task by its ID
        
        Args:
            task_id (int): Database ID of the task
            
        Returns:
            task: Task object if found, None otherwise
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
            row = cursor.fetchone()
            cursor.close()
            
            if row:
                return self._create_task_from_row(row)
            return None
            
        except Error as e:
            print(f"❌ Error fetching task by ID: {e}")
            return None
    
    def update_task_status(self, task_id, status, completed):
        """
        Updates task status in the database
        
        Args:
            task_id (int): Database ID of the task
            status (str): New status
            completed (bool): Completion status
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            cursor = self.connection.cursor()
            query = """
                UPDATE tasks 
                SET status = %s, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """
            cursor.execute(query, (status, task_id))
            affected_rows = cursor.rowcount
            cursor.close()
            
            if affected_rows > 0:
                print(f"✅ Task ID {task_id} status updated successfully")
                return True
            else:
                print(f"❌ No task found with ID {task_id}")
                return False
                
        except Error as e:
            print(f"❌ Error updating task status: {e}")
            return False
    
    def update_task(self, task_obj):
        """
        Updates complete task information in database
        
        Args:
            task_obj (task): Task object with updated information
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            cursor = self.connection.cursor()
            
            # Handle datetime conversion
            due_date_str = None
            if task_obj.due_date:
                if isinstance(task_obj.due_date, datetime):
                    due_date_str = task_obj.due_date.strftime('%Y-%m-%d %H:%M:%S')
                else:
                    due_date_str = task_obj.due_date
            
            query = """
                UPDATE tasks 
                SET title = %s, description = %s, category = %s, 
                    status = %s, due_date = %s, priority = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """
            
            values = (
                task_obj.title,
                task_obj.description,  # Use description instead of descrp
                task_obj.category,
                task_obj.status,
                due_date_str,
                getattr(task_obj, 'priority', 'medium'),
                task_obj.id
            )
            
            cursor.execute(query, values)
            affected_rows = cursor.rowcount
            cursor.close()
            
            return affected_rows > 0
            
        except Error as e:
            print(f"❌ Error updating task: {e}")
            return False
    
    def delete_task(self, task_id):
        """
        Deletes a task from the database
        
        Args:
            task_id (int): Database ID of the task to delete
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
            affected_rows = cursor.rowcount
            cursor.close()
            
            if affected_rows > 0:
                print(f"✅ Task ID {task_id} deleted successfully")
                return True
            else:
                print(f"❌ No task found with ID {task_id}")
                return False
                
        except Error as e:
            print(f"❌ Error deleting task: {e}")
            return False
    
    def get_tasks_by_status(self, status):
        """
        Retrieves tasks filtered by status
        
        Args:
            status (str): Status to filter by
            
        Returns:
            list: List of task objects with specified status
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM tasks WHERE status = %s ORDER BY created_at DESC", (status,))
            rows = cursor.fetchall()
            cursor.close()
            
            tasks = []
            for row in rows:
                task_obj = self._create_task_from_row(row)
                tasks.append(task_obj)
            
            return tasks
            
        except Error as e:
            print(f"❌ Error fetching tasks by status: {e}")
            return []
    
    def get_upcoming_tasks(self, hours_ahead=24):
        """
        Gets tasks that are due within specified hours
        
        Args:
            hours_ahead (int): Number of hours to look ahead
            
        Returns:
            list: List of upcoming task objects
        """
        try:
            cursor = self.connection.cursor()
            query = """
                SELECT * FROM tasks 
                WHERE due_date IS NOT NULL 
                AND due_date <= DATE_ADD(NOW(), INTERVAL %s HOUR)
                AND due_date >= NOW()
                AND status != 'completed'
                ORDER BY due_date ASC
            """
            cursor.execute(query, (hours_ahead,))
            rows = cursor.fetchall()
            cursor.close()
            
            upcoming_tasks = []
            for row in rows:
                task_obj = self._create_task_from_row(row)
                upcoming_tasks.append(task_obj)
            
            return upcoming_tasks
            
        except Error as e:
            print(f"❌ Error fetching upcoming tasks: {e}")
            return []
    
    def get_overdue_tasks(self):
        """
        Gets tasks that are overdue
        
        Returns:
            list: List of overdue task objects
        """
        try:
            cursor = self.connection.cursor()
            query = """
                SELECT * FROM tasks 
                WHERE due_date IS NOT NULL 
                AND due_date < NOW()
                AND status != 'completed'
                ORDER BY due_date ASC
            """
            cursor.execute(query)
            rows = cursor.fetchall()
            cursor.close()
            
            overdue_tasks = []
            for row in rows:
                task_obj = self._create_task_from_row(row)
                overdue_tasks.append(task_obj)
            
            return overdue_tasks
            
        except Error as e:
            print(f"❌ Error fetching overdue tasks: {e}")
            return []
    
    def search_tasks(self, search_term):
        """
        Searches tasks by title, description, or category
        
        Args:
            search_term (str): Term to search for
            
        Returns:
            list: List of matching task objects
        """
        try:
            cursor = self.connection.cursor()
            search_pattern = f"%{search_term}%"
            query = """
                SELECT * FROM tasks 
                WHERE title LIKE %s 
                OR description LIKE %s 
                OR category LIKE %s
                ORDER BY created_at DESC
            """
            cursor.execute(query, (search_pattern, search_pattern, search_pattern))
            rows = cursor.fetchall()
            cursor.close()
            
            tasks = []
            for row in rows:
                task_obj = self._create_task_from_row(row)
                tasks.append(task_obj)
            
            return tasks
            
        except Error as e:
            print(f"❌ Error searching tasks: {e}")
            return []
    
    def get_task_count_by_status(self):
        """
        Gets count of tasks grouped by status
        
        Returns:
            dict: Dictionary with status counts
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT 
                    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
                    SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as incomplete,
                    COUNT(*) as total
                FROM tasks
            """)
            row = cursor.fetchone()
            cursor.close()
            
            if row:
                return {
                    'completed': int(row[0]) if row[0] is not None else 0,  # type: ignore
                    'incomplete': int(row[1]) if row[1] is not None else 0,  # type: ignore
                    'total': int(row[2]) if row[2] is not None else 0  # type: ignore
                }
            else:
                return {'completed': 0, 'incomplete': 0, 'total': 0}
            
        except Error as e:
            print(f"❌ Error getting task statistics: {e}")
            return {'completed': 0, 'incomplete': 0, 'total': 0}
    
    def _create_task_from_row(self, row):
        """
        Private method to create task object from database row
        
        Args:
            row: Database row tuple
            
        Returns:
            task: Task object created from row data
        """
        # Our database schema: id, title, description, due_date, priority, category, status, created_at, updated_at
        task_obj = task(
            title=row[1],                                    # title
            description=row[2] if row[2] else "",            # description  
            due_date=row[3],                                 # due_date
            category=row[5] if row[5] else "General",        # category
            status=row[6] if row[6] else "pending"           # status
        )
        task_obj.id = row[0]        # id
        # Set priority if available
        if len(row) > 4 and row[4]:
            task_obj.priority = row[4]  # priority
        else:
            task_obj.priority = "medium"
            
        # Set legacy compatibility properties
        task_obj.tsk_completed = (row[6] == 'completed') if len(row) > 6 else False
        
        return task_obj
