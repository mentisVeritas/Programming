class MenuRenderer:
    @staticmethod
    def show_main_menu(user):
        print(f"\n--- {user.role.upper()} MENU ---")
        print(f"Logged in as: {user.full_name}")
        print("-" * 20)

        if user.role == "Admin":
            print("1. View System Logs")
            print("2. Manage Users (Add/Delete)")
            print("3. Generate System Report")
        elif user.role == "Teacher":
            print("1. Mark Attendance")
            print("2. Add Grade")
            print("3. View Analytics")
        elif user.role == "Student":
            print("1. View My Grades")
            print("2. View My Attendance")
            print("3. View Progress Report")

        print("0. Logout")
        print("E. Exit Program")