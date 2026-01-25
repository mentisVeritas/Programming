from ui.console_io import ConsoleIO
from common.decorators.require_role import require_role


class StudentController:
    def __init__(self, grade_repo, attn_repo, grade_service, attn_service, report_service):
        self.grade_repo = grade_repo
        self.attn_repo = attn_repo
        self.grade_service = grade_service
        self.attn_service = attn_service
        self.report_service = report_service
        self.current_user = None

    @require_role(["Student"])
    def run_student_menu(self, user):
        self.current_user = user
        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header(f"Student Portal - {user.full_name}")
            print("1. View My Grades")
            print("2. View My Attendance")
            print("3. Download Progress Report (TXT)")
            print("0. Back to Main Menu")

            choice = ConsoleIO.get_input("Select option")

            if choice == "1":
                self._show_grades()
            elif choice == "2":
                self._show_attendance()
            elif choice == "3":
                self._download_report()
            elif choice == "0":
                break

    def _show_grades(self):
        # Получаем оценки текущего студента
        grades = self.grade_repo.get_by_student(self.current_user.id)
        avg = self.grade_service.get_student_average(self.current_user.id)

        print("\n--- MY GRADES ---")
        if not grades:
            print("No grades recorded yet.")
        for g in grades:
            print(f"{g.subject}: {g.grade} | Date: {g.date}")

        print(f"\nOVERALL AVERAGE: {avg:.2f}")
        input("\nPress Enter to return...")

    def _show_attendance(self):
        pct = self.attn_service.get_attendance_percentage(self.current_user.id)
        print(f"\n--- ATTENDANCE ---")
        print(f"Your current attendance rate: {pct:.1f}%")
        if pct < 80:
            print("⚠️ Warning: Your attendance is below 80%!")
        input("\nPress Enter to return...")

    def _download_report(self):
        grades = self.grade_repo.get_by_student(self.current_user.id)
        avg = self.grade_service.get_student_average(self.current_user.id)
        attn = self.attn_service.get_attendance_percentage(self.current_user.id)

        path = self.report_service.generate_student_txt_report(
            self.current_user, grades, avg, attn
        )
        ConsoleIO.show_message(f"Report successfully generated: {path}")
        input("Press Enter...")