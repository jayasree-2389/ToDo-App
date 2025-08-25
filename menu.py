class menu:
    @staticmethod
    def show_menu():
        print("\n--- TO-DO APP MENU ---")
        print("1. Add Task")
        print("2. Remove Task")
        print("3. Update Task Status")
        print("4. Show All Tasks")
        print("5. Search for Task")
        print("6. Exit ")
        
    @staticmethod
    def display_task(task):
        if task:
            print(task)
        else:
            print("Task not found.")

    @staticmethod
    def display_all_tasks(tasks):
        if not tasks:
            print("No tasks available.")
        else:
            for task in tasks:
                print(task)

    @staticmethod
    def get_input(prompt):
        return input(prompt)