from task_dao import TaskDAO
from controller import TaskController
from notifier import Notifier

def main():
    print(" Welcome to Todo App!")
    
    try:
        task_dao = TaskDAO()
        controller = TaskController(task_dao)
        enable_notifications = input("\nEnable background notifications? (y/n): ").lower().strip()
        
        if enable_notifications == 'y' or enable_notifications == 'yes':
            notifier = Notifier(task_dao)
            notifier.start_notifications_thread()
            print(" Background notifications enabled")
        else:
            print(" Notifications disabled")
        controller.run()
        
    except Exception as e:
        print(f" Error: {e}")
        print( " Make sure MySQL server is running and database is set up.")
        print(" Run 'python setup_database.py' to create the database and tables.")
        print(" Install mysql-connector-python: pip install mysql-connector-python")

if __name__ == "__main__":
    main()