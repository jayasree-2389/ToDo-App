"""
Controller Layer - Business Logic
Handles the business logic and coordinates between View and Model/DAO
Implements MVC architecture pattern - Controller component
"""

from task_dao import TaskDAO
from tasks import task
from datetime import datetime
import logging

class TodoController:
    """
    Controller class that handles business logic for Todo operations
    Mediates between View layer (Menu) and Data Access layer (DAO)
    Implements validation, error handling, and business rules
    """
    
    def __init__(self):
        try:
            self.task_dao = TaskDAO()
            self.current_tasks = []
            print("✅ TodoController initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing TodoController: {e}")
            raise
    
    def add_task(self, title, description="", category="General", due_date=None):
        """
        Business logic for adding a new task
        Includes validation and error handling
        
        Args:
            title (str): Task title
            description (str): Task description
            category (str): Task category
            due_date (datetime or str): Due date
            
        Returns:
            dict: Result with success status and message
        """
        try:
            # Input validation
            validation_result = self._validate_task_input(title, description, category)
            if not validation_result['valid']:
                return {
                    'success': False, 
                    'message': validation_result['message'],
                    'task_id': None
                }
            
            # Process due date
            processed_due_date = self._process_due_date(due_date)
            
            # Create task object
            new_task = task(
                title=title.strip(),
                description=description.strip(),
                category=category.strip() if category else "General",
                due_date=processed_due_date
            )
            
            # Save to database via DAO
            task_id = self.task_dao.create_task(new_task)
            
            if task_id:
                return {
                    'success': True,
                    'message': f"Task '{title}' added successfully!",
                    'task_id': task_id
                }
            else:
                return {
                    'success': False,
                    'message': "Failed to add task to database",
                    'task_id': None
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f"Error adding task: {str(e)}",
                'task_id': None
            }
    
    def get_all_tasks(self):
        """
        Retrieves all tasks from database with error handling
        
        Returns:
            dict: Result with success status, tasks list, and count
        """
        try:
            self.current_tasks = self.task_dao.get_all_tasks()
            return {
                'success': True,
                'tasks': self.current_tasks,
                'count': len(self.current_tasks),
                'message': f"Retrieved {len(self.current_tasks)} tasks successfully"
            }
        except Exception as e:
            return {
                'success': False,
                'tasks': [],
                'count': 0,
                'message': f"Error retrieving tasks: {str(e)}"
            }
    
    def get_task_by_index(self, index):
        """
        Gets a task by its index in current tasks list
        
        Args:
            index (int): Index in current tasks list
            
        Returns:
            dict: Result with task object if found
        """
        try:
            if not self.current_tasks:
                self.get_all_tasks()  # Refresh tasks list
            
            if 0 <= index < len(self.current_tasks):
                return {
                    'success': True,
                    'task': self.current_tasks[index],
                    'message': "Task found"
                }
            else:
                return {
                    'success': False,
                    'task': None,
                    'message': f"Invalid task number. Please enter a number between 1 and {len(self.current_tasks)}"
                }
        except Exception as e:
            return {
                'success': False,
                'task': None,
                'message': f"Error getting task: {str(e)}"
            }
    
    def mark_task_completed(self, task_index):
        """
        Marks a task as completed with business logic validation
        
        Args:
            task_index (int): Index of task in current list (0-based)
            
        Returns:
            dict: Result with success status and message
        """
        try:
            task_result = self.get_task_by_index(task_index)
            if not task_result['success']:
                return task_result
            
            task_obj = task_result['task']
            
            # Business rule: Check if already completed
            if task_obj.tsk_completed:
                return {
                    'success': False,
                    'message': f"Task '{task_obj.title}' is already completed!"
                }
            
            # Update task object
            task_obj.mark_task_completed()
            
            # Update in database
            success = self.task_dao.update_task_status(
                task_obj.id,
                task_obj.status,
                task_obj.tsk_completed
            )
            
            if success:
                return {
                    'success': True,
                    'message': f"Task '{task_obj.title}' marked as completed!"
                }
            else:
                return {
                    'success': False,
                    'message': "Failed to update task in database"
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f"Error marking task as completed: {str(e)}"
            }
    
    def mark_task_incomplete(self, task_index):
        """
        Marks a task as incomplete with business logic validation
        
        Args:
            task_index (int): Index of task in current list (0-based)
            
        Returns:
            dict: Result with success status and message
        """
        try:
            task_result = self.get_task_by_index(task_index)
            if not task_result['success']:
                return task_result
            
            task_obj = task_result['task']
            
            # Business rule: Check if already incomplete
            if not task_obj.tsk_completed:
                return {
                    'success': False,
                    'message': f"Task '{task_obj.title}' is already incomplete!"
                }
            
            # Update task object
            task_obj.mark_task_incomplete()
            
            # Update in database
            success = self.task_dao.update_task_status(
                task_obj.id,
                task_obj.status,
                task_obj.tsk_completed
            )
            
            if success:
                return {
                    'success': True,
                    'message': f"Task '{task_obj.title}' marked as incomplete!"
                }
            else:
                return {
                    'success': False,
                    'message': "Failed to update task in database"
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f"Error marking task as incomplete: {str(e)}"
            }
    
    def remove_task(self, task_index):
        """
        Removes a task from database with business logic
        
        Args:
            task_index (int): Index of task in current list (0-based)
            
        Returns:
            dict: Result with success status and message
        """
        try:
            task_result = self.get_task_by_index(task_index)
            if not task_result['success']:
                return task_result
            
            task_obj = task_result['task']
            task_title = task_obj.title
            
            # Delete from database
            success = self.task_dao.delete_task(task_obj.id)
            
            if success:
                # Remove from current list
                self.current_tasks.pop(task_index)
                return {
                    'success': True,
                    'message': f"Task '{task_title}' removed successfully!"
                }
            else:
                return {
                    'success': False,
                    'message': "Failed to remove task from database"
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f"Error removing task: {str(e)}"
            }
    
    def search_tasks(self, search_term):
        """
        Searches tasks with business logic
        
        Args:
            search_term (str): Term to search for
            
        Returns:
            dict: Result with matching tasks
        """
        try:
            if not search_term or search_term.strip() == "":
                return {
                    'success': False,
                    'tasks': [],
                    'count': 0,
                    'message': "Search term cannot be empty"
                }
            
            matching_tasks = self.task_dao.search_tasks(search_term.strip())
            return {
                'success': True,
                'tasks': matching_tasks,
                'count': len(matching_tasks),
                'message': f"Found {len(matching_tasks)} matching tasks"
            }
            
        except Exception as e:
            return {
                'success': False,
                'tasks': [],
                'count': 0,
                'message': f"Error searching tasks: {str(e)}"
            }
    
    def get_tasks_by_status(self, status):
        """
        Gets tasks filtered by status
        
        Args:
            status (str): Status to filter by
            
        Returns:
            dict: Result with filtered tasks
        """
        try:
            tasks = self.task_dao.get_tasks_by_status(status)
            return {
                'success': True,
                'tasks': tasks,
                'count': len(tasks),
                'message': f"Found {len(tasks)} tasks with status '{status}'"
            }
        except Exception as e:
            return {
                'success': False,
                'tasks': [],
                'count': 0,
                'message': f"Error getting tasks by status: {str(e)}"
            }
    
    def get_upcoming_tasks(self, hours_ahead=24):
        """
        Gets upcoming tasks for notification system
        
        Args:
            hours_ahead (int): Hours to look ahead
            
        Returns:
            dict: Result with upcoming tasks
        """
        try:
            upcoming_tasks = self.task_dao.get_upcoming_tasks(hours_ahead)
            return {
                'success': True,
                'tasks': upcoming_tasks,
                'count': len(upcoming_tasks),
                'message': f"Found {len(upcoming_tasks)} upcoming tasks"
            }
        except Exception as e:
            return {
                'success': False,
                'tasks': [],
                'count': 0,
                'message': f"Error getting upcoming tasks: {str(e)}"
            }
    
    def get_overdue_tasks(self):
        """
        Gets overdue tasks
        
        Returns:
            dict: Result with overdue tasks
        """
        try:
            overdue_tasks = self.task_dao.get_overdue_tasks()
            return {
                'success': True,
                'tasks': overdue_tasks,
                'count': len(overdue_tasks),
                'message': f"Found {len(overdue_tasks)} overdue tasks"
            }
        except Exception as e:
            return {
                'success': False,
                'tasks': [],
                'count': 0,
                'message': f"Error getting overdue tasks: {str(e)}"
            }
    
    def get_task_statistics(self):
        """
        Returns comprehensive task statistics for reporting
        
        Returns:
            dict: Detailed statistics about tasks
        """
        try:
            # Get basic counts from DAO
            status_counts = self.task_dao.get_task_count_by_status()
            
            # Get additional statistics
            upcoming_result = self.get_upcoming_tasks()
            overdue_result = self.get_overdue_tasks()
            
            total_tasks = status_counts['total']
            completed_tasks = status_counts['completed']
            incomplete_tasks = status_counts['incomplete']
            upcoming_count = upcoming_result['count']
            overdue_count = overdue_result['count']
            
            # Calculate completion rate with proper type casting
            # Note: We know these are integers from the DAO, but type checker doesn't
            total_tasks_int = int(total_tasks) if total_tasks is not None else 0  # type: ignore
            completed_tasks_int = int(completed_tasks) if completed_tasks is not None else 0  # type: ignore
            
            completion_rate = round(
                (completed_tasks_int / total_tasks_int * 100) if total_tasks_int > 0 else 0, 2
            )
            
            statistics = {
                'total_tasks': total_tasks_int,
                'completed_tasks': completed_tasks_int,
                'incomplete_tasks': int(incomplete_tasks) if incomplete_tasks is not None else 0,  # type: ignore
                'upcoming_tasks': upcoming_count,
                'overdue_tasks': overdue_count,
                'completion_rate': completion_rate,
                'productivity_score': self._calculate_productivity_score(
                    completed_tasks, overdue_count, total_tasks
                )
            }
            
            return {
                'success': True,
                'statistics': statistics,
                'message': "Statistics retrieved successfully"
            }
            
        except Exception as e:
            return {
                'success': False,
                'statistics': {},
                'message': f"Error getting statistics: {str(e)}"
            }
    
    def _validate_task_input(self, title, description, category):
        """
        Private method to validate task input data
        
        Args:
            title (str): Task title
            description (str): Task description
            category (str): Task category
            
        Returns:
            dict: Validation result
        """
        # Title validation
        if not title or title.strip() == "":
            return {'valid': False, 'message': "Task title cannot be empty"}
        
        if len(title.strip()) > 255:
            return {'valid': False, 'message': "Task title too long (max 255 characters)"}
        
        # Description validation (optional but has limits)
        if description and len(description) > 1000:
            return {'valid': False, 'message': "Task description too long (max 1000 characters)"}
        
        # Category validation
        if category and len(category) > 100:
            return {'valid': False, 'message': "Task category too long (max 100 characters)"}
        
        return {'valid': True, 'message': "Input validation passed"}
    
    def _process_due_date(self, due_date):
        """
        Private method to process and validate due date input
        
        Args:
            due_date: Due date in various formats
            
        Returns:
            datetime or None: Processed due date
        """
        if not due_date:
            return None
        
        if isinstance(due_date, datetime):
            return due_date
        
        if isinstance(due_date, str):
            try:
                # Try common date formats
                formats = [
                    "%Y-%m-%d %H:%M:%S",
                    "%Y-%m-%d %H:%M",
                    "%Y-%m-%d",
                    "%d/%m/%Y %H:%M",
                    "%d/%m/%Y"
                ]
                
                for fmt in formats:
                    try:
                        return datetime.strptime(due_date.strip(), fmt)
                    except ValueError:
                        continue
                
                print(f"⚠️  Warning: Invalid date format '{due_date}'. Using no due date.")
                return None
                
            except Exception:
                print(f"⚠️  Warning: Could not process due date '{due_date}'. Using no due date.")
                return None
        
        return None
    
    def _calculate_productivity_score(self, completed, overdue, total):
        """
        Private method to calculate a productivity score
        
        Args:
            completed (int): Number of completed tasks
            overdue (int): Number of overdue tasks
            total (int): Total number of tasks
            
        Returns:
            float: Productivity score (0-100)
        """
        if total == 0:
            return 100.0
        
        # Base score from completion rate
        completion_score = (completed / total) * 100
        
        # Penalty for overdue tasks
        overdue_penalty = (overdue / total) * 20  # Max 20% penalty
        
        # Final score (minimum 0)
        productivity_score = max(0, completion_score - overdue_penalty)
        
        return round(productivity_score, 1)
    
    def validate_connection(self):
        """
        Validates database connection through DAO
        
        Returns:
            dict: Connection status result
        """
        try:
            # Try to get task count as connection test
            self.task_dao.get_task_count_by_status()
            return {
                'success': True,
                'message': "Database connection is healthy"
            }
        except Exception as e:
            return {
                'success': False,
                'message': f"Database connection error: {str(e)}"
            }
