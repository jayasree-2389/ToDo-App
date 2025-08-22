"""
Notification System for Todo List Application
Updated to work with MVC+DAO architecture
Uses Controller to access database through DAO pattern
"""

import time
import threading
from datetime import datetime, timedelta

class Notifier:
    """
    Notification system that works with MVC+DAO architecture
    Uses TodoController to get upcoming tasks from database
    Runs in background thread with daemon mode for clean shutdown
    """
    
    def __init__(self, controller):
        """
        Initialize notifier with TodoController reference
        
        Args:
            controller (TodoController): Controller instance for database access
        """
        self.controller = controller  # Reference to TodoController
        self.running = True
        self.notification_thread = None
        print("🔔 Notifier initialized with MVC+DAO architecture")
    
    def start_notifications_thread(self):
        """
        Starts notification system in a separate daemon thread
        Daemon thread automatically terminates when main program exits
        
        Returns:
            threading.Thread: The notification thread
        """
        try:
            if self.notification_thread and self.notification_thread.is_alive():
                print("🔔 Notification system is already running!")
                return self.notification_thread
            
            self.running = True
            self.notification_thread = threading.Thread(
                target=self.notifications, 
                daemon=True,  # Daemon thread for clean shutdown
                name="NotificationThread"
            )
            self.notification_thread.start()
            
            print("🔔 Notification thread started successfully")
            return self.notification_thread
            
        except Exception as e:
            print(f"❌ Error starting notification thread: {e}")
            return None
    
    def notifications(self):
        """
        Main notification loop that runs in background thread
        Checks database for upcoming tasks via controller (MVC pattern)
        Provides different types of notifications based on urgency
        """
        print("🔔 Notification system active - checking every 2 minutes")
        print("📅 Monitoring tasks due within 24 hours")
        
        notification_count = 0
        last_notification_time = datetime.now()
        
        try:
            while self.running:
                try:
                    current_time = datetime.now()
                    
                    # Get upcoming and overdue tasks through controller
                    upcoming_result = self.controller.get_upcoming_tasks(hours_ahead=24)
                    overdue_result = self.controller.get_overdue_tasks()
                    
                    notifications_sent = 0
                    
                    # Process overdue tasks (highest priority)
                    if overdue_result['success'] and overdue_result['count'] > 0:
                        notifications_sent += self._notify_overdue_tasks(overdue_result['tasks'])
                    
                    # Process upcoming tasks
                    if upcoming_result['success'] and upcoming_result['count'] > 0:
                        notifications_sent += self._notify_upcoming_tasks(upcoming_result['tasks'])
                    
                    # Send summary if notifications were sent
                    if notifications_sent > 0:
                        self._send_summary_notification(notifications_sent, current_time)
                        notification_count += notifications_sent
                    else:
                        # Periodic "all clear" message
                        if (current_time - last_notification_time).total_seconds() > 3600:  # Every hour
                            print(f"🔔 [{current_time.strftime('%H:%M')}] All tasks are on track! ✨")
                            last_notification_time = current_time
                    
                    # Sleep for 2 minutes before next check
                    time.sleep(120)  # 120 seconds = 2 minutes
                    
                except Exception as e:
                    print(f"❌ Error in notification loop: {e}")
                    print("🔄 Continuing notification monitoring...")
                    time.sleep(120)  # Continue after error
                    
        except KeyboardInterrupt:
            print("\n🔕 Notification system interrupted by user")
        except Exception as e:
            print(f"❌ Critical error in notification system: {e}")
        finally:
            print(f"🔕 Notification system stopped. Total notifications sent: {notification_count}")
    
    def _notify_overdue_tasks(self, overdue_tasks):
        """
        Sends notifications for overdue tasks
        
        Args:
            overdue_tasks (list): List of overdue task objects
            
        Returns:
            int: Number of notifications sent
        """
        if not overdue_tasks:
            return 0
        
        current_time = datetime.now()
        notifications_sent = 0
        
        print(f"\n🚨 OVERDUE ALERT [{current_time.strftime('%Y-%m-%d %H:%M')}]")
        print("=" * 60)
        
        for task in overdue_tasks:
            overdue_duration = current_time - task.due_date
            days_overdue = overdue_duration.days
            hours_overdue = overdue_duration.seconds // 3600
            
            urgency_level = "🔥 CRITICAL" if days_overdue > 7 else "🚨 HIGH"
            
            print(f"{urgency_level} - Task: {task.title}")
            print(f"   📅 Was due: {task.due_date.strftime('%Y-%m-%d %H:%M')}")
            print(f"   ⏰ Overdue by: {days_overdue} days, {hours_overdue} hours")
            print(f"   🏷️  Category: {task.category}")
            
            if task.descrp:
                print(f"   📝 Description: {task.descrp}")
            
            notifications_sent += 1
        
        print("=" * 60)
        return notifications_sent
    
    def _notify_upcoming_tasks(self, upcoming_tasks):
        """
        Sends notifications for upcoming tasks based on urgency
        
        Args:
            upcoming_tasks (list): List of upcoming task objects
            
        Returns:
            int: Number of notifications sent
        """
        if not upcoming_tasks:
            return 0
        
        current_time = datetime.now()
        notifications_sent = 0
        
        # Categorize tasks by urgency
        urgent_tasks = []      # Due within 2 hours
        soon_tasks = []        # Due within 8 hours
        today_tasks = []       # Due within 24 hours
        
        for task in upcoming_tasks:
            time_until_due = task.due_date - current_time
            hours_until_due = time_until_due.total_seconds() / 3600
            
            if hours_until_due <= 2:
                urgent_tasks.append(task)
            elif hours_until_due <= 8:
                soon_tasks.append(task)
            else:
                today_tasks.append(task)
        
        # Send notifications by urgency level
        if urgent_tasks:
            notifications_sent += self._send_urgent_notifications(urgent_tasks, current_time)
        
        if soon_tasks:
            notifications_sent += self._send_soon_notifications(soon_tasks, current_time)
        
        if today_tasks:
            notifications_sent += self._send_today_notifications(today_tasks, current_time)
        
        return notifications_sent
    
    def _send_urgent_notifications(self, tasks, current_time):
        """Send notifications for tasks due within 2 hours"""
        print(f"\n⚡ URGENT REMINDER [{current_time.strftime('%H:%M')}]")
        print("🔥 Tasks due within 2 hours!")
        print("-" * 50)
        
        for task in tasks:
            time_until_due = task.due_date - current_time
            minutes_until_due = int(time_until_due.total_seconds() / 60)
            
            print(f"⚡ {task.title}")
            print(f"   ⏰ Due in: {minutes_until_due} minutes")
            print(f"   📅 Due time: {task.due_date.strftime('%H:%M')}")
            print(f"   🏷️  Category: {task.category}")
        
        return len(tasks)
    
    def _send_soon_notifications(self, tasks, current_time):
        """Send notifications for tasks due within 8 hours"""
        print(f"\n📢 REMINDER [{current_time.strftime('%H:%M')}]")
        print("⏰ Tasks due soon (within 8 hours)")
        print("-" * 50)
        
        for task in tasks:
            time_until_due = task.due_date - current_time
            hours_until_due = int(time_until_due.total_seconds() / 3600)
            
            print(f"📢 {task.title}")
            print(f"   ⏰ Due in: {hours_until_due} hours")
            print(f"   📅 Due time: {task.due_date.strftime('%Y-%m-%d %H:%M')}")
        
        return len(tasks)
    
    def _send_today_notifications(self, tasks, current_time):
        """Send notifications for tasks due today"""
        print(f"\n📅 TODAY'S SCHEDULE [{current_time.strftime('%H:%M')}]")
        print("📋 Tasks due later today")
        print("-" * 50)
        
        for task in tasks:
            print(f"📅 {task.title}")
            print(f"   📅 Due: {task.due_date.strftime('%H:%M')}")
            print(f"   🏷️  Category: {task.category}")
        
        return len(tasks)
    
    def _send_summary_notification(self, notification_count, current_time):
        """
        Sends a summary notification
        
        Args:
            notification_count (int): Number of notifications sent
            current_time (datetime): Current timestamp
        """
        print(f"\n📊 NOTIFICATION SUMMARY [{current_time.strftime('%H:%M')}]")
        print(f"🔔 {notification_count} task reminder(s) sent")
        print("💡 Stay productive and manage your time effectively!")
        print("=" * 60)
    
    def stop_notifications(self):
        """
        Stops the notification system gracefully
        """
        self.running = False
        
        if self.notification_thread and self.notification_thread.is_alive():
            print("🔕 Stopping notification system...")
            # Give thread time to finish current cycle
            time.sleep(0.5)
        
        print("🔕 Notification system stopped successfully")
    
    def get_notification_status(self):
        """
        Returns current status of notification system
        
        Returns:
            dict: Status information
        """
        return {
            'running': self.running,
            'thread_active': self.notification_thread and self.notification_thread.is_alive(),
            'thread_name': self.notification_thread.name if self.notification_thread else None
        }
    
    def test_notifications(self):
        """
        Test method to verify notification system works
        Sends a one-time notification check
        """
        try:
            print("🧪 Testing notification system...")
            
            # Get test data through controller
            upcoming_result = self.controller.get_upcoming_tasks(hours_ahead=168)  # 1 week
            overdue_result = self.controller.get_overdue_tasks()
            
            print("📊 Test Results:")
            print(f"   ⏰ Upcoming tasks (1 week): {upcoming_result['count']}")
            print(f"   🚨 Overdue tasks: {overdue_result['count']}")
            
            if upcoming_result['count'] > 0 or overdue_result['count'] > 0:
                print("✅ Notification system test passed - tasks found for monitoring")
            else:
                print("✅ Notification system test passed - no tasks require immediate attention")
            
            return True
            
        except Exception as e:
            print(f"❌ Notification system test failed: {e}")
            return False
