import time
from datetime import datetime
import threading

class Notifier:
    def start_notifications_thread(self):
        thread = threading.Thread(target=self.notifications, daemon=True)
        thread.start()
        return thread
    
    def __init__(self, todo_list):
        self.todo_list = todo_list
        self.running = True

    def notifications(self):
        print("Notification service started (checking every 5 minutes)...")
        last_notified = set()  # Keep track of already notified tasks
        
        try:
            while self.running:
                current = datetime.now()
                current_str = current.strftime("%Y-%m-%d %H:%M")
                
                for task in self.todo_list.upcoming_tasks():
                    if task.due_date:
                        # Handle both string and datetime due_date
                        if isinstance(task.due_date, str):
                            try:
                                # Try to parse different date formats
                                if ' ' in task.due_date:
                                    task_datetime = datetime.strptime(task.due_date, "%Y-%m-%d %H:%M")
                                else:
                                    task_datetime = datetime.strptime(task.due_date, "%Y-%m-%d")
                            except ValueError:
                                continue  # Skip if date format is invalid
                        else:
                            task_datetime = task.due_date
                        
                        # Only notify if task is due within the next 5 minutes and not already notified
                        time_diff = (task_datetime - current).total_seconds()
                        task_key = f"{task.task_no}_{task.title}"
                        
                        if 0 <= time_diff <= 300:  # Due within 5 minutes (300 seconds)
                            if task_key not in last_notified:
                                print(f"\n🔔 REMINDER: '{task.title}' is due now!")
                                last_notified.add(task_key)
                        elif time_diff < 0:  # Task is overdue
                            if task_key not in last_notified:
                                overdue_hours = abs(time_diff) / 3600
                                if overdue_hours < 24:
                                    print(f"\n⚠️  OVERDUE: '{task.title}' was due {int(overdue_hours)} hours ago!")
                                else:
                                    print(f"\n⚠️  OVERDUE: '{task.title}' was due {int(overdue_hours/24)} days ago!")
                                last_notified.add(task_key)
                
                # Sleep for 5 minutes (300 seconds) before checking again
                time.sleep(300)
                
        except KeyboardInterrupt:
            print("\nNotification service deactivated!")
        except Exception as e:
            print(f"\nError in notification service: {e}")

    def stop_notifications(self):
        self.running = False

 
