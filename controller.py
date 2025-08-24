from menu import menu
from task_dao import TaskDAO

class TaskController:
    def __init__(self, dao):
        self.dao = dao

    def run(self):
        while True:
            menu.show_menu()
            choice = menu.get_input("Enter choice (1-7): ")

            if choice == "1":
                title = menu.get_input("Enter title: ")
                description = menu.get_input("Enter description: ")
                category = menu.get_input("Enter category: ")
                due_date = menu.get_input("Enter due date (YYYY-MM-DD): ")
                task = self.dao.add_task(title, description, category, due_date)
                print("Task added successfully!")
                menu.display_task(task)

            elif choice == "2":
                task_no = int(menu.get_input("Enter task number to remove: "))
                removed = self.dao.remove_task(task_no)
                if removed:
                    print("Task removed successfully!")
                else:
                    print("Task not found.")

            elif choice == "3":
                task_no = int(menu.get_input("Enter task number to update: "))
                status = menu.get_input("Enter status (completed/not-completed): ")
                updated = self.dao.update_status(task_no, status)
                if updated:
                    print("Task updated successfully!")
                    menu.display_task(updated)
                else:
                    print("Task not found.")

            elif choice == "4":
                tasks = self.dao.get_all_tasks()
                menu.display_all_tasks(tasks)


            elif choice == "5":
                keyword = menu.get_input("Enter task number or title to search: ")
                results = self.dao.search_task(keyword)
                if results:
                    menu.display_all_tasks(results)
                else:
                    print("No matching tasks found.")

            elif choice == "6":
                print("Exiting app")
                break

            else:
                print("Invalid choice. Please try again.")