from ui.console_io import ConsoleIO
from common.decorators.require_role import require_role


class AdminController:
    def __init__(self, user_repo, report_service):
        self.user_repo = user_repo
        self.report_service = report_service
        self.current_user = None

    @require_role(["Admin"])
    def run_admin_menu(self, user):
        self.current_user = user
        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("Admin Control Panel")
            print("1. View All Registered Users")
            print("2. View System Logs (Audit Trail)")
            print("3. Export User List to CSV")
            print("0. Back to Main Menu")

            choice = ConsoleIO.get_input("Select option")

            if choice == "1":
                self._view_users()
            elif choice == "2":
                self._view_logs()
            elif choice == "3":
                self._export_csv()
            elif choice == "0":
                break

    def _view_users(self):
        users = self.user_repo.get_all()
        print("\n--- REGISTERED USERS ---")
        print(f"{'ID':<5} | {'Role':<10} | {'Username':<15} | {'Full Name'}")
        print("-" * 50)
        for u in users:
            print(f"{u.id:<5} | {u.role:<10} | {u.username:<15} | {u.full_name}")
        input("\nPress Enter to return...")

    def _view_logs(self):
        print("\n--- SYSTEM LOGS (logs.txt) ---")
        try:
            with open("logs.txt", "r", encoding="utf-8") as f:
                logs = f.readlines()
                if not logs:
                    print("Logs are empty.")
                else:
                    # Показываем последние 20 записей
                    for line in logs[-20:]:
                        print(line.strip())
        except FileNotFoundError:
            print("Error: logs.txt file not found.")
        input("\nPress Enter to return...")

    def _export_csv(self):
        users = self.user_repo.get_all()
        path = self.report_service.generate_admin_csv_summary(users, self.user_repo)
        ConsoleIO.show_message(f"System summary exported to: {path}")
        input("Press Enter...")