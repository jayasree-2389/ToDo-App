from task_dao import TaskDAO
from controller import TaskController
from notifier import Notifier

def main():
    task_dao = TaskDAO()
    controller = TaskController(task_dao)
    print(" Welcome to Todo App!")
    enable_notifications = input("Enable background notifications? (y/n): ").lower().strip()
    
    if enable_notifications == 'y' or enable_notifications == 'yes':
        notifier = Notifier(task_dao)
        notifier.start_notifications_thread()
        print("Background notifications enabled")
    else:
        print("Notifications disabled")
    controller.run()

if __name__ == "__main__":
    main()