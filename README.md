# Todo List Application - MVC+DAO Architecture

A comprehensive command-line Todo List application built with Python, featuring MVC (Model-View-Controller) architecture with DAO (Data Access Object) pattern and MySQL database integration.

## 🚀 Features

### Core Features
- ✅ **Add Tasks** - Create tasks with titles, descriptions, due dates, priorities, and categories
- 📋 **View Tasks** - Display tasks with detailed information and filtering options
- ✏️ **Update Tasks** - Modify task details and change status
- ❌ **Delete Tasks** - Remove completed or unwanted tasks
- � **Search Tasks** - Find tasks by title, description, category, or priority
- 📊 **Task Statistics** - View completion rates and productivity insights

### Advanced Features
- 🔔 **Smart Notifications** - Background monitoring with daemon threads
- ⏰ **Due Date Tracking** - Automatic overdue detection and upcoming task alerts
- �️ **Category Management** - Organize tasks by custom categories
- ⚡ **Priority Levels** - Low, Medium, High, and Critical priority classification
- 📈 **Progress Tracking** - Comprehensive task completion statistics

### Technical Features
- 🏗️ **MVC Architecture** - Clean separation of concerns
- 💾 **Database Integration** - MySQL with connection pooling
- 🔒 **DAO Pattern** - Abstract database operations
- 🧵 **Threading Support** - Non-blocking notification system
- 🛡️ **Error Handling** - Comprehensive exception management
- ⚙️ **Environment Config** - Secure database configuration

## 📋 Requirements

### System Requirements
- **Python 3.8+** (Recommended: Python 3.12)
- **MySQL Server 8.0+** (or MySQL 5.7+)
- **MySQL Workbench** (recommended for database management)

### Python Dependencies
```
mysql-connector-python>=8.0.33
python-dotenv>=1.0.0
```

## 🔧 Installation

### 1. Clone or Download the Project
```bash
git clone <repository-url>
cd Todo-list
```

### 2. Install Python Dependencies
```bash
pip install mysql-connector-python python-dotenv
```

### 3. Setup MySQL Database
1. **Start MySQL Server**
   - Windows: Start MySQL service via Services or MySQL Workbench
   - macOS: `brew services start mysql`
   - Linux: `sudo systemctl start mysql`

2. **Create Database User** (Optional - if not using root)
   ```sql
   CREATE USER 'todouser'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON todo_app.* TO 'todouser'@'localhost';
   FLUSH PRIVILEGES;
   ```

### 4. Configure Environment
Create a `.env` file in the project root:
```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=todo_app
```

**⚠️ Security Note**: Never commit the `.env` file to version control!

### 5. Initialize Database
Run the setup script to create database and tables:
```bash
python setup_database.py
```

This script will:
- Test MySQL connection
- Create the `todo_app` database
- Create the `tasks` table with proper indexes
- Optionally insert sample data for testing

## 🚀 Usage

### Starting the Application
```bash
python main.py
```

### Main Menu Options

```
🎯 Todo List Manager - MVC+DAO Architecture
============================================
1. 📝 Add New Task
2. 📋 View All Tasks
3. 📄 View Tasks (Detailed)
4. ✏️  Update Task
5. ❌ Delete Task
6. 🔍 Search Tasks
7. 📊 Task Statistics
8. ⏰ View Upcoming Tasks
9. � View Overdue Tasks
10. 🔔 Toggle Notifications
11. 📤 Exit Application
============================================
```

### Task Management

#### Adding Tasks
- **Title**: Required, up to 255 characters
- **Description**: Optional detailed description
- **Due Date**: Format: YYYY-MM-DD HH:MM (24-hour format)
- **Priority**: low, medium, high, critical
- **Category**: Custom category for organization

#### Task Status Management
- **Pending**: Default status for new tasks
- **Completed**: Mark tasks as done
- **Cancelled**: Mark tasks as cancelled

#### Search and Filtering
- Search by title, description, category, or priority
- View upcoming tasks (next 24 hours by default)
- View overdue tasks with time calculations
- Filter by status and category

### Notification System

The notification system runs in a background daemon thread and provides:

#### Notification Types
- 🔥 **Critical Overdue**: Tasks overdue by more than 7 days
- 🚨 **High Priority Overdue**: Tasks overdue by 1-7 days
- ⚡ **Urgent**: Tasks due within 2 hours
- 📢 **Soon**: Tasks due within 8 hours
- � **Today**: Tasks due within 24 hours

#### Notification Features
- Runs every 2 minutes in background
- Non-blocking operation (daemon thread)
- Automatic categorization by urgency
- Summary notifications with statistics
- Graceful shutdown with main application

## 🏗️ Architecture

### MVC+DAO Pattern

```
📁 Project Structure
├── main.py              # Application entry point
├── menu.py              # View Layer (User Interface)
├── controller.py        # Controller Layer (Business Logic)
├── tasks.py             # Model Layer (Data Model)
├── task_dao.py          # DAO Layer (Database Operations)
├── database.py          # Database Connection Management
├── notifier.py          # Notification System
├── setup_database.py    # Database Setup Script
├── todolist.py          # Legacy TodoList class (compatibility)
└── .env                 # Environment Configuration
```

### Component Responsibilities

#### 1. Model Layer (`tasks.py`)
- **Task Class**: Data model with validation
- **Attributes**: ID, title, description, due_date, priority, category, status
- **Methods**: Validation, formatting, string representation

#### 2. View Layer (`menu.py`)
- **Menu Class**: User interface and input handling
- **Methods**: Display menus, collect user input, format output
- **Features**: Error handling, input validation, rich formatting

#### 3. Controller Layer (`controller.py`)
- **TodoController Class**: Business logic coordination
- **Methods**: Task management, validation, statistics calculation
- **Features**: Data validation, error handling, DAO coordination

#### 4. DAO Layer (`task_dao.py`)
- **TaskDAO Class**: Database operations abstraction
- **Methods**: CRUD operations, search, filtering, statistics
- **Features**: SQL injection protection, connection management

#### 5. Database Layer (`database.py`)
- **DatabaseConnection Class**: Singleton connection management
- **Features**: Connection pooling, automatic table creation, error handling

### Database Schema

```sql
CREATE TABLE tasks (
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
);
```

## 🧪 Testing and Troubleshooting

### Database Connection Issues

If you encounter connection errors:

1. **Check MySQL Service**:
   ```bash
   # Windows
   net start mysql

   # Check if MySQL is listening
   netstat -an | findstr 3306
   ```

2. **Verify Credentials**:
   - Test connection in MySQL Workbench
   - Ensure `.env` file has correct credentials
   - Check if user has proper permissions

3. **Common Error Solutions**:
   - `Error 2003`: MySQL server not running
   - `Error 1045`: Wrong username/password
   - `Error 1049`: Database doesn't exist (run setup_database.py)

### Testing the Application

1. **Run Database Setup**:
   ```bash
   python setup_database.py
   ```

2. **Test Basic Functionality**:
   - Add a few test tasks
   - Update task status
   - Search for tasks
   - Enable notifications

3. **Test Notification System**:
   - Add tasks with due dates within 24 hours
   - Enable notifications in the menu
   - Observe background monitoring in terminal

## 🛠️ Development and Customization

### Extending the Application

#### Adding New Task Fields
1. Update `Task` class in `tasks.py`
2. Modify database schema in `setup_database.py`
3. Update DAO methods in `task_dao.py`
4. Add UI fields in `menu.py`

#### Custom Notification Types
1. Extend `Notifier` class in `notifier.py`
2. Add new notification methods
3. Customize timing intervals
4. Add notification persistence

#### Database Migrations
- Create migration scripts for schema changes
- Update `setup_database.py` for new installations
- Test with existing data

### Code Quality

The application follows Python best practices:
- **Type Hints**: Comprehensive type annotations
- **Error Handling**: Try-catch blocks with specific exceptions
- **Documentation**: Detailed docstrings and comments
- **Code Organization**: Clear separation of concerns
- **Input Validation**: Sanitization and validation at multiple layers

## 📚 API Reference

### Controller Methods

```python
# Task Management
controller.add_task(title, description, due_date, priority, category)
controller.get_all_tasks()
controller.update_task(task_id, **updates)
controller.delete_task(task_id)

# Search and Filtering
controller.search_tasks(query, search_by)
controller.get_upcoming_tasks(hours_ahead)
controller.get_overdue_tasks()
controller.get_tasks_by_status(status)

# Statistics
controller.get_task_statistics()
controller.get_category_breakdown()
```

### Task Model Properties

```python
task = Task(title, description, due_date, priority, category)
task.id                # Auto-generated database ID
task.title             # Required string (max 255 chars)
task.description       # Optional text
task.due_date          # datetime object or None
task.priority          # 'low', 'medium', 'high', 'critical'
task.category          # String, default 'General'
task.status            # 'pending', 'completed', 'cancelled'
```

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Install development dependencies
4. Run tests before submitting

### Code Style
- Follow PEP 8 guidelines
- Use type hints
- Write comprehensive docstrings
- Add error handling for all database operations

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **MySQL Connector/Python**: Database connectivity
- **Python dotenv**: Environment variable management
- **Threading**: Background notification system
- **MVC Pattern**: Clean architecture implementation

## 📞 Support

If you encounter issues:

1. Check the troubleshooting section above
2. Verify your MySQL setup and connection
3. Ensure all dependencies are installed correctly
4. Review the error messages for specific guidance

For additional help, please create an issue with:
- Your operating system
- Python version
- MySQL version
- Error messages and stack traces
- Steps to reproduce the issue

---

**Built with ❤️ using Python and MySQL**

*Last Updated: December 2024*

### Design Patterns Implemented

- **MVC Pattern**: Separation of concerns between presentation, business logic, and data
- **DAO Pattern**: Abstraction layer for data access operations
- **Singleton Pattern**: Database connection management
- **Factory Pattern**: Object creation from database records

## Requirements

- Python 3.6 or higher
- MySQL Server (5.7 or higher)
- MySQL Workbench (for database management)
- Required Python packages (install via pip):
  - `mysql-connector-python`
  - `python-dotenv`

## Installation

### Step 1: Download Project
1. Clone or download the project files
2. Navigate to the project directory

### Step 2: Install Dependencies
```bash
pip install mysql-connector-python python-dotenv
```

### Step 3: Setup Database
1. Install MySQL Server and MySQL Workbench
2. Create a new database user (or use existing)
3. Update database configuration in `.env` file:

```env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=todolist_db
DB_PORT=3306
```

### Step 4: Initialize Database
```bash
python setup_database.py
```

### Step 5: Run Application
```bash
python main.py
```

## Usage

### Running the Application

```bash
python main.py
```

### Menu Options

The application provides the following menu options:

1. **Add Tasks** - Create new tasks with details
2. **Remove Tasks** - Delete existing tasks
3. **Mark Task as Done** - Mark tasks as completed
4. **Mark Task as Incomplete** - Revert completed tasks
5. **Show Tasks** - Display all tasks with details
6. **Notify** - Start notification system for due dates
7. **Exit** - Close the application

### Adding a Task

When adding a task, you'll be prompted for:
- **Title**: Brief description of the task
- **Description**: Detailed description (optional)
- **Category**: Task category (e.g., "proftask", "prsnltsk")
- **Due Date**: Format: `YYYY-MM-DD HH:MM` (e.g., "2025-08-25 14:30")

### Example Usage

```
Enter your choice: 1
Title: Complete Python project
Description: Finish the todo list application
Category[proftask/prsnltsk]: proftask
Due Date and Time (YYYY-MM-DD HH:MM): 2025-08-25 17:00
Task added successfully.
```

## Notification System

The application includes a background notification system that:
- Runs in a separate daemon thread
- Checks for upcoming tasks every 2 minutes
- Alerts when tasks are due
- Automatically terminates when the main application exits

## Code Examples

### Creating a Task
```python
new_task = task(
    title="Buy groceries",
    description="Milk, bread, eggs",
    due_date=datetime(2025, 8, 22, 10, 0),
    category="personal"
)
```

### Managing Tasks
```python
todo_list = TodoList()
todo_list.add_task("Study Python", "Learn OOP concepts")
todo_list.mark_task_done(0)
todo_list.show_tasks()
```

## File Descriptions

### `main.py`
Entry point that creates a Menu instance and starts the application.

### `menu.py`
Contains the Menu class that:
- Displays user interface
- Handles user input and menu navigation
- Coordinates between TodoList and Notifier
- Manages the main application loop

### `todolist.py`
Contains the TodoList class that:
- Manages a collection of tasks
- Provides methods for adding, removing, and modifying tasks
- Handles task status updates
- Filters upcoming tasks

### `tasks.py`
Contains the task class that:
- Represents individual tasks with attributes
- Provides methods for status management
- Includes string representation for display
- Contains commented inheritance examples

### `notifier.py`
Contains the Notifier class that:
- Runs background notifications
- Uses threading for non-blocking operation
- Monitors due dates and alerts users
- Provides clean shutdown capabilities

## Future Enhancements

The codebase includes commented implementations for:
- **Professional Tasks** (`ProfTask`): Tasks with project associations
- **Personal Tasks** (`PrsnlTask`): Tasks with personal categories
- **Database Integration**: Potential for SQL database connectivity
- **Enhanced Categories**: More sophisticated task categorization

## Technical Details

### Threading
- Uses daemon threads for background notifications
- Ensures clean application shutdown
- Non-blocking notification system

### Date Handling
- Uses Python's `datetime` module
- Supports custom date format parsing
- Handles invalid date input gracefully

### Error Handling
- Input validation for menu choices
- Date format validation
- Task number boundary checking

## Development

To extend the application:

1. **Add new task types**: Implement the commented `ProfTask` and `PrsnlTask` classes
2. **Database integration**: Add DAO (Data Access Object) pattern for persistence
3. **GUI interface**: Replace command-line interface with graphical interface
4. **Task priorities**: Add priority levels to tasks
5. **Task categories**: Implement more sophisticated categorization

## Contributing

When contributing to this project:
1. Follow the existing OOP design patterns
2. Maintain proper encapsulation
3. Add appropriate error handling
4. Update documentation for new features

## License

This project is open source and available for educational purposes.

---

**Note**: This is a learning project demonstrating Object-Oriented Programming concepts in Python with practical application in task management.
