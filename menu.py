"""
View Layer - User Interface
Handles user interactions and displays information
Updated to use MVC architecture with DAO pattern
"""

from controller import TodoController
from notifier import Notifier
from datetime import datetime
import threading

class Menu:
    """
    View class that handles user interface and interactions
    Part of MVC architecture - View component
    Delegates business logic to Controller layer
    """
    
    def __init__(self):
        try:
            print("🚀 Initializing Todo List Manager...")
            
            # Initialize controller (MVC pattern)
            self.controller = TodoController()
            
            # Test database connection
            connection_test = self.controller.validate_connection()
            if not connection_test['success']:
                print(f"⚠️  Warning: {connection_test['message']}")
            
            # Initialize notifier
            self.notifier = None
            
            print("✅ Todo List Manager initialized successfully!")
            
        except Exception as e:
            print(f"❌ Error initializing application: {e}")
            raise
    
    def display_menu(self):
        """
        Displays the simplified main menu options to user
        """
        print("""
╔════════════════════════════════════════════════════╗
║                TODO LIST MANAGER                   ║
║              MVC + DAO Architecture                ║
║              Database: MySQL                       ║
╠════════════════════════════════════════════════════╣
║  1. 📝 Add Task                                   ║
║  2. 🗑️  Remove Task                               ║
║  3. ✅ Mark Task Done                             ║
║  4. ⏳ Mark Task Incomplete                       ║
║  5. ⏰ Show Upcoming Tasks                        ║
║  6. � Notify                                      ║
║  7. 👋 Exit                                       ║
╚═══════════════════════════════════════════════════╝
        """)
    
    def run(self):
        """
        Simplified main application loop
        Handles user input and menu navigation using MVC pattern
        """
        print("🎉 Welcome to Todo List Manager!")
        print("📱 Enhanced with Database Integration")
        print("🏗️  Built with MVC Architecture + DAO Pattern")
        print("=" * 60)
        
        while True:
            try:
                self.display_menu()
                choice = input("👉 Enter your choice (1-7): ").strip()
                
                if choice == "1":
                    self._handle_add_task()
                elif choice == "2":
                    self._handle_remove_task()
                elif choice == "3":
                    self._handle_mark_completed()
                elif choice == "4":
                    self._handle_mark_incomplete()
                elif choice == "5":
                    self._handle_show_upcoming_tasks()
                elif choice == "6":
                    self._handle_notifications()
                elif choice == "7":
                    self._handle_exit()
                    break
                else:
                    print("❌ Invalid choice! Please enter a number between 1-7.")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Application interrupted. Goodbye!")
                self._cleanup_and_exit()
                break
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                print("🔄 Continuing with application...")
            
            input("\n⏸️  Press Enter to continue...")
            print("\n" + "="*60)
    
    def _handle_add_task(self):
        """
        Handles adding a new task through controller
        Enhanced with better input validation and user experience
        """
        print("\n📝 ADD NEW TASK")
        print("=" * 50)
        
        try:
            # Get task details from user
            title = input("📋 Task Title: ").strip()
            if not title:
                print("❌ Title cannot be empty!")
                return
            
            description = input("📄 Description (optional): ").strip()
            category = input("🏷️  Category (optional): ").strip() or "General"
            
            # Get due date with better format handling
            due_date = None
            due_date_input = input("📅 Due Date and Time (YYYY-MM-DD HH:MM, optional): ").strip()
            
            if due_date_input:
                try:
                    due_date = datetime.strptime(due_date_input, "%Y-%m-%d %H:%M")
                    print(f"📅 Due date set: {due_date.strftime('%Y-%m-%d %H:%M')}")
                except ValueError:
                    print("❌ Invalid date format! Task will be created without due date.")
                    due_date = None
            
            # Use controller to add task (MVC pattern)
            result = self.controller.add_task(title, description, category, due_date)
            
            # Display result
            if result['success']:
                print(f"✅ {result['message']}")
                print(f"🆔 Task ID: {result['task_id']}")
            else:
                print(f"❌ {result['message']}")
                
        except Exception as e:
            print(f"❌ Error adding task: {e}")
    
    def _handle_remove_task(self):
        """
        Handles removing a task through controller
        """
        print("\n🗑️  REMOVE TASK")
        print("=" * 50)
        
        try:
            # Get current tasks
            result = self.controller.get_all_tasks()
            if not result['success'] or result['count'] == 0:
                print("📭 No tasks available to remove!")
                return
            
            # Display tasks with numbers
            tasks = result['tasks']
            self._display_tasks_list(tasks, "Tasks Available for Removal")
            
            # Get user choice
            try:
                task_num = int(input(f"\n🔢 Enter task number to remove (1-{len(tasks)}): ")) - 1
                
                # Use controller to remove task
                remove_result = self.controller.remove_task(task_num)
                
                if remove_result['success']:
                    print(f"✅ {remove_result['message']}")
                else:
                    print(f"❌ {remove_result['message']}")
                    
            except ValueError:
                print("❌ Please enter a valid number!")
                
        except Exception as e:
            print(f"❌ Error removing task: {e}")
    
    def _handle_mark_completed(self):
        """
        Handles marking a task as completed through controller
        """
        print("\n✅ MARK TASK AS COMPLETED")
        print("=" * 50)
        
        try:
            # Get incomplete tasks only
            result = self.controller.get_tasks_by_status("Not Completed")
            if not result['success'] or result['count'] == 0:
                print("🎉 All tasks are completed! Great job!")
                return
            
            # Display incomplete tasks
            tasks = result['tasks']
            self._display_tasks_list(tasks, "Incomplete Tasks")
            
            # Get user choice
            try:
                task_num = int(input(f"\n🔢 Enter task number to mark as completed (1-{len(tasks)}): ")) - 1
                
                # Find the actual task in all tasks
                all_tasks_result = self.controller.get_all_tasks()
                all_tasks = all_tasks_result['tasks']
                selected_task = tasks[task_num]
                
                # Find index in all tasks
                actual_index = next(i for i, t in enumerate(all_tasks) if t.id == selected_task.id)
                
                # Use controller to mark as completed
                mark_result = self.controller.mark_task_completed(actual_index)
                
                if mark_result['success']:
                    print(f"✅ {mark_result['message']}")
                else:
                    print(f"❌ {mark_result['message']}")
                    
            except ValueError:
                print("❌ Please enter a valid number!")
            except (IndexError, StopIteration):
                print("❌ Invalid task selection!")
                
        except Exception as e:
            print(f"❌ Error marking task as completed: {e}")
    
    def _handle_mark_incomplete(self):
        """
        Handles marking a task as incomplete through controller
        """
        print("\n⏳ MARK TASK AS INCOMPLETE")
        print("=" * 50)
        
        try:
            # Get completed tasks only
            result = self.controller.get_tasks_by_status("Completed")
            if not result['success'] or result['count'] == 0:
                print("📝 No completed tasks to mark as incomplete!")
                return
            
            # Display completed tasks
            tasks = result['tasks']
            self._display_tasks_list(tasks, "Completed Tasks")
            
            # Get user choice
            try:
                task_num = int(input(f"\n🔢 Enter task number to mark as incomplete (1-{len(tasks)}): ")) - 1
                
                # Find the actual task in all tasks
                all_tasks_result = self.controller.get_all_tasks()
                all_tasks = all_tasks_result['tasks']
                selected_task = tasks[task_num]
                
                # Find index in all tasks
                actual_index = next(i for i, t in enumerate(all_tasks) if t.id == selected_task.id)
                
                # Use controller to mark as incomplete
                mark_result = self.controller.mark_task_incomplete(actual_index)
                
                if mark_result['success']:
                    print(f"✅ {mark_result['message']}")
                else:
                    print(f"❌ {mark_result['message']}")
                    
            except ValueError:
                print("❌ Please enter a valid number!")
            except (IndexError, StopIteration):
                print("❌ Invalid task selection!")
                
        except Exception as e:
            print(f"❌ Error marking task as incomplete: {e}")
    



    def _handle_show_upcoming_tasks(self):
        """
        Handles displaying upcoming tasks through controller
        """
        print("\n⏰ UPCOMING TASKS (Next 24 Hours)")
        print("=" * 60)
        
        try:
            result = self.controller.get_upcoming_tasks(24)
            
            if result['success']:
                if result['count'] > 0:
                    self._display_tasks_detailed(result['tasks'], "Upcoming Tasks")
                    print(f"\n📊 Total upcoming: {result['count']} tasks")
                else:
                    print("✨ No tasks due in the next 24 hours!")
            else:
                print(f"❌ {result['message']}")
                
        except Exception as e:
            print(f"❌ Error displaying upcoming tasks: {e}")
    

    def _handle_notifications(self):
        """
        Handles starting/stopping the notification system through controller
        """
        print("\n🔔 NOTIFICATION SYSTEM")
        print("=" * 50)
        
        try:
            if self.notifier is None:
                # Create notifier with controller
                self.notifier = Notifier(self.controller)
                
                # Start notification thread
                notification_thread = self.notifier.start_notifications_thread()
                
                print("🔔 Notification system started successfully!")
                print("📅 Monitoring upcoming tasks every 2 minutes...")
                print("💡 Notifications will run in the background")
            else:
                # Toggle notification system
                status = self.notifier.get_notification_status()
                if status['thread_active']:
                    self.notifier.stop_notifications()
                    print("🔕 Notification system stopped")
                else:
                    self.notifier.start_notifications_thread()
                    print("🔔 Notification system restarted!")
                
        except Exception as e:
            print(f"❌ Error managing notifications: {e}")
    
    def _handle_exit(self):
        """
        Handles application exit with proper cleanup
        """
        print("\n👋 GOODBYE!")
        print("=" * 50)
        
        try:
            # Stop notifications if running
            if self.notifier:
                self.notifier.stop_notifications()
            
            # Get final statistics
            stats_result = self.controller.get_task_statistics()
            if stats_result['success']:
                stats = stats_result['statistics']
                print("📊 Final Session Summary:")
                print(f"   📋 Total Tasks: {stats['total_tasks']}")
                print(f"   ✅ Completed: {stats['completed_tasks']}")
                print(f"   🎯 Completion Rate: {stats['completion_rate']}%")
            
            self._cleanup_and_exit()
            print("✅ Application closed successfully!")
            print("🙏 Thank you for using Todo List Manager!")
            
        except Exception as e:
            print(f"❌ Error during exit: {e}")
            self._cleanup_and_exit()
    
    def _cleanup_and_exit(self):
        """
        Cleanup database connections and resources
        """
        try:
            # Graceful shutdown - no database cleanup needed with autocommit
            print("👋 Goodbye!")
        except Exception as e:
            print(f"⚠️  Warning during cleanup: {e}")
    
    def _display_tasks_list(self, tasks, title="Tasks"):
        """
        Displays a simple numbered list of tasks
        
        Args:
            tasks (list): List of task objects to display
            title (str): Title for the task list
        """
        print(f"\n📋 {title} ({len(tasks)} total):")
        print("-" * 60)
        
        for i, task in enumerate(tasks, 1):
            status_icon = "✅" if task.tsk_completed else "⏳"
            due_info = ""
            if task.due_date:
                due_info = f" | Due: {task.due_date.strftime('%Y-%m-%d %H:%M')}"
            
            print(f"{i}. {status_icon} {task.title}{due_info}")
            if task.descrp:
                print(f"   📝 {task.descrp}")
    
    def _display_tasks_detailed(self, tasks, title="Tasks"):
        """
        Displays detailed information about tasks with enhanced formatting
        
        Args:
            tasks (list): List of task objects to display
            title (str): Title for the task list
        """
        print(f"\n📋 {title} ({len(tasks)} total):")
        print("=" * 80)
        
        for i, task in enumerate(tasks, 1):
            status_icon = "✅" if task.tsk_completed else "⏳"
            
            # Format due date with urgency indicators
            due_date_display = "No due date"
            urgency_icon = ""
            
            if task.due_date:
                due_date_display = task.due_date.strftime("%Y-%m-%d %H:%M")
                
                # Check if overdue or urgent
                now = datetime.now()
                if task.due_date < now and not task.tsk_completed:
                    urgency_icon = "  OVERDUE"
                elif (task.due_date - now).total_seconds() < 86400:  # 24 hours
                    urgency_icon = " URGENT"
            
            print(f"\n{i}. {status_icon} {task.title}{urgency_icon}")
            print(f"   🆔 ID: {task.id}")
            print(f"   📄 Description: {task.descrp or 'No description'}")
            print(f"   🏷️  Category: {task.category}")
            print(f"   📅 Due Date: {due_date_display}")
            print(f"   📊 Status: {task.status}")
