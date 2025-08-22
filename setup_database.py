"""
Database Setup Script for Todo List Application
Creates database and tables for MVC+DAO architecture

Run this script before using the application for the first time
or when you need to reset the database structure.
"""

import sys
import os
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error

def load_environment():
    """
    Load environment variables from .env file
    
    Returns:
        dict: Database configuration parameters
    """
    # Load .env file
    load_dotenv()
    
    config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'todo_app')
    }
    
    return config

def test_mysql_connection(config):
    """
    Test MySQL server connection (without specific database)
    
    Args:
        config (dict): Database configuration
        
    Returns:
        bool: True if connection successful
    """
    try:
        # Test connection without database
        test_config = config.copy()
        del test_config['database']  # Remove database from config for initial test
        
        connection = mysql.connector.connect(**test_config)
        
        if connection.is_connected():
            print("✅ MySQL server connection successful")
            connection.close()
            return True
        else:
            print("❌ Could not connect to MySQL server")
            return False
            
    except Error as e:
        print(f"❌ MySQL connection error: {e}")
        print("\n🔧 Troubleshooting Tips:")
        print("   1. Make sure MySQL server is running")
        print("   2. Check your .env file configuration")
        print("   3. Verify username and password are correct")
        print("   4. Ensure MySQL Workbench can connect successfully")
        return False

def create_database(config):
    """
    Create the todo application database if it doesn't exist
    
    Args:
        config (dict): Database configuration
        
    Returns:
        bool: True if database created or already exists
    """
    try:
        # Connect without specifying database
        conn_config = config.copy()
        database_name = conn_config.pop('database')
        
        connection = mysql.connector.connect(**conn_config)
        cursor = connection.cursor()
        
        # Create database if it doesn't exist
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database_name}")
        print(f"✅ Database '{database_name}' created successfully (or already exists)")
        
        cursor.close()
        connection.close()
        return True
        
    except Error as e:
        print(f"❌ Error creating database: {e}")
        return False

def create_tables(config):
    """
    Create all necessary tables for the todo application
    
    Args:
        config (dict): Database configuration
        
    Returns:
        bool: True if all tables created successfully
    """
    try:
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        # Create tasks table
        create_tasks_table = """CREATE TABLE tasks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            description TEXT,
            due_date DATETIME,
            priority ENUM('low', 'medium', 'high', 'critical') DEFAULT 'medium',
            category VARCHAR(100) DEFAULT 'General',
            status ENUM('pending', 'completed', 'cancelled') DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_due_date (due_date),
            INDEX idx_status (status),
            INDEX idx_category (category),
            INDEX idx_priority (priority)
        )
        """
        
        cursor.execute(create_tasks_table)
        print("✅ Tasks table created successfully")
        
        # You can add more tables here if needed in the future
        # For example: users, categories, task_attachments, etc.
        
        connection.commit()
        cursor.close()
        connection.close()
        
        return True
        
    except Error as e:
        print(f"❌ Error creating tables: {e}")
        return False

def insert_sample_data(config):
    """
    Insert sample data for testing (optional)
    
    Args:
        config (dict): Database configuration
        
    Returns:
        bool: True if sample data inserted successfully
    """
    try:
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        # Sample tasks
        sample_tasks = [
            (
                "Complete Database Setup", 
                "Set up MySQL database with proper tables and relationships",
                "2024-12-29 18:00:00",
                "high",
                "Development"
            ),
            (
                "Test MVC Architecture", 
                "Verify all components work together correctly",
                "2024-12-30 10:00:00",
                "medium",
                "Testing"
            ),
            (
                "Write Project Documentation", 
                "Create comprehensive README and API documentation",
                "2025-01-02 15:00:00",
                "low",
                "Documentation"
            )
        ]
        
        insert_query = """
        INSERT INTO tasks (title, description, due_date, priority, category)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        cursor.executemany(insert_query, sample_tasks)
        connection.commit()
        
        print(f"✅ Inserted {cursor.rowcount} sample tasks")
        
        cursor.close()
        connection.close()
        
        return True
        
    except Error as e:
        print(f"❌ Error inserting sample data: {e}")
        return False

def verify_setup(config):
    """
    Verify database setup by querying tables
    
    Args:
        config (dict): Database configuration
        
    Returns:
        bool: True if verification successful
    """
    try:
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        # Check if tasks table exists and count records
        cursor.execute("SHOW TABLES LIKE 'tasks'")
        table_exists = cursor.fetchone()
        
        if table_exists:
            cursor.execute("SELECT COUNT(*) FROM tasks")
            result = cursor.fetchone()
            if result:
                # MySQL COUNT(*) returns an integer, display it directly
                print(f"✅ Verification successful - Tasks table contains {result[0]} records")  # type: ignore
            else:
                print("✅ Verification successful - Tasks table created but empty")
        else:
            print("❌ Verification failed - Tasks table not found")
            return False
        
        cursor.close()
        connection.close()
        
        return True
        
    except Error as e:
        print(f"❌ Verification error: {e}")
        return False

def main():
    """
    Main setup function
    """
    print("🚀 Todo List Database Setup")
    print("=" * 50)
    
    # Step 1: Load environment configuration
    print("\n📋 Step 1: Loading configuration...")
    config = load_environment()
    print(f"   Database: {config['database']}")
    print(f"   Host: {config['host']}")
    print(f"   User: {config['user']}")
    
    # Step 2: Test MySQL connection
    print("\n🔌 Step 2: Testing MySQL connection...")
    if not test_mysql_connection(config):
        print("\n❌ Setup failed! Please fix MySQL connection issues.")
        sys.exit(1)
    
    # Step 3: Create database
    print("\n🏗️  Step 3: Creating database...")
    if not create_database(config):
        print("\n❌ Setup failed! Could not create database.")
        sys.exit(1)
    
    # Step 4: Create tables
    print("\n📊 Step 4: Creating tables...")
    if not create_tables(config):
        print("\n❌ Setup failed! Could not create tables.")
        sys.exit(1)
    
    # Step 5: Ask about sample data
    print("\n🎯 Step 5: Sample data (optional)")
    while True:
        choice = input("   Would you like to insert sample tasks? (y/n): ").lower()
        if choice in ['y', 'yes']:
            if insert_sample_data(config):
                print("   ✅ Sample data inserted successfully")
            break
        elif choice in ['n', 'no']:
            print("   ⏭️  Skipping sample data insertion")
            break
        else:
            print("   Please enter 'y' for yes or 'n' for no")
    
    # Step 6: Verify setup
    print("\n✅ Step 6: Verifying setup...")
    if verify_setup(config):
        print("\n🎉 Database setup completed successfully!")
        print("\n📚 Next Steps:")
        print("   1. Run 'python main.py' to start the Todo application")
        print("   2. Use the menu to add, view, and manage your tasks")
        print("   3. Enable notifications to get reminders for due tasks")
        print("\n💡 Tips:")
        print("   • Keep your .env file secure and never commit it to version control")
        print("   • Run this setup script again if you need to reset the database")
        print("   • Check the README.md for more detailed usage instructions")
    else:
        print("\n❌ Setup verification failed!")
        print("   Please check the error messages above and try again.")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Setup interrupted by user")
        print("   You can run this script again anytime to complete the setup")
    except Exception as e:
        print(f"\n❌ Unexpected error during setup: {e}")
        print("   Please report this issue if the problem persists")
        sys.exit(1)
