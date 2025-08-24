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
        last_notified = set() 
        
        try:
            while self.running:
                current = datetime.now()
                current_str = current.strftime("%Y-%m-%d %H:%M")
                
                for task in self.todo_list.upcoming_tasks():
                    if task.due_date:
                        if isinstance(task.due_date, str):
                            try:
                                if ' ' in task.due_date:
                                    task_datetime = datetime.strptime(task.due_date, "%Y-%m-%d %H:%M")
                                else:
                                    task_datetime = datetime.strptime(task.due_date, "%Y-%m-%d")
                            except ValueError:
                                continue  
                        else:
                            task_datetime = task.due_date
                        
                        time_diff = (task_datetime - current).total_seconds()
                        task_key = f"{task.task_no}_{task.title}"
                        
                        if 0 <= time_diff <= 300: 
                            if task_key not in last_notified:
                                print(f"\nREMINDER: '{task.title}' is due now!")
                                last_notified.add(task_key)
                        elif time_diff < 0:  
                            if task_key not in last_notified:
                                overdue_hours = abs(time_diff) / 3600
                                if overdue_hours < 24:
                                    print(f"\n OVERDUE: '{task.title}' was due {int(overdue_hours)} hours ago!")
                                else:
                                    print(f"\n OVERDUE: '{task.title}' was due {int(overdue_hours/24)} days ago!")
                                last_notified.add(task_key)
                
                time.sleep(300)
                
        except KeyboardInterrupt:
            print("\nNotification service deactivated!")
        except Exception as e:
            print(f"\nError in notification service: {e}")

    def stop_notifications(self):
        self.running = False

 
