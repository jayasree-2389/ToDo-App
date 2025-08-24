import sqlite3
import os

try:
    import mysql.connector
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False
    print("Warning: mysql-connector-python not installed. Using SQLite as fallback.")

def get_connection():
    if MYSQL_AVAILABLE:
        try:
            connection = mysql.connector.connect(
                host="localhost",
                user="root",         
                password="Jsree@2348", 
                database="todo_app1"
            )
            return connection, "mysql"
        except mysql.connector.Error as e:
            print(f"MySQL connection failed: {e}")
            print("Falling back to SQLite...")
  
    # SQLite fallback
    db_path = os.path.join(os.path.dirname(__file__), 'todoapp.db')
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row  
    
    cursor = connection.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            task_no INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            category TEXT,
            due_date TEXT,
            status TEXT DEFAULT 'not-completed'
        )
    ''')
    connection.commit()
    cursor.close()
    
    return connection, "sqlite"
    
    return connection

def is_mysql_connection(connection):
    """Check if the connection is MySQL or SQLite"""
    return hasattr(connection, 'database') and MYSQL_AVAILABLE