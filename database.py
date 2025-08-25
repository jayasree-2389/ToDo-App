import mysql.connector
from mysql.connector import Error

def get_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",         
            password="Jsree@2348"
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            cursor.execute("CREATE DATABASE IF NOT EXISTS todo_app1")
            cursor.execute("USE todo_app1")
            cursor.close()
            connection.close()
            connection = mysql.connector.connect(
                host="localhost",
                user="root",         
                password="Jsree@2348", 
                database="todo_app1"
            )
            print("Successfully connected to MySQL database")
            return connection
        
    except Error as e:
        print(f"Error while connecting to MySQL: {e}")
        raise

def create_tables(connection):
    try:
        cursor = connection.cursor()
        create_table_query = '''
        CREATE TABLE IF NOT EXISTS tasks (
            task_no INT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            description TEXT,
            category VARCHAR(100),
            due_date DATE,
            status VARCHAR(50) DEFAULT 'not-completed'
        )
        '''
        cursor.execute(create_table_query)
        connection.commit()
        cursor.close()
        print("Tasks table created successfully")
        
    except Error as e:
        print(f"Error creating table: {e}")
        raise