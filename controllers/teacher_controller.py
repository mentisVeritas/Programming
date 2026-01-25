from ui.console_io import ConsoleIO
from common.decorators.require_role import require_role


class TeacherController:
    def __init__(self, user_repo, add_grade_uc, mark_attn_uc, grade_service, attn_service):
        self.user_repo = user_repo
        self.add_grade_uc = add_grade_uc
        self.mark_attn_uc = mark_attn_uc
        self.grade_service = grade_service
        self.attn_service = attn_service
        self.current_user = None

    @require_role(["Teacher"])
    def run_teacher_menu(self, user):  # поменяй название аргумента на user для ясности
        self.current_user = user
        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header(f"Teacher Panel - {user.full_name}")
            print("1. Mark Attendance")
            print("2. Add Grade")
            print("3. View Student Analytics")
            print("0. Back to Main Menu")

            choice = ConsoleIO.get_input("Select option")

            if choice == "1":
                self._mark_attendance()
            elif choice == "2":
                self._add_grade()
            elif choice == "3":
                self._view_analytics()
            elif choice == "0":
                break

    def _get_student_selection(self):
        students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        print("\n--- Student List ---")
        for s in students:
            print(f"ID: {s.id} | Name: {s.full_name}")

        while True:
            sid = ConsoleIO.get_input("Enter Student ID (or '0' to cancel)")
            if sid == "0":
                return None

            # Проверяем, существует ли такой студент
            student = self.user_repo.get_by_id(sid)
            if student and student.role == "Student":
                return sid
            else:
                ConsoleIO.show_error(f"Student with ID {sid} not found. Please try again.")

    def _mark_attendance(self):
        student_id = self._get_student_selection()
        date = ConsoleIO.get_input("Date (YYYY-MM-DD)")
        status = ConsoleIO.get_input("Status (1 for Present, 0 for Absent)")
        status_str = "Present" if status == "1" else "Absent"

        self.mark_attn_uc.execute(student_id, date, status_str, self.current_user)
        ConsoleIO.show_message("Attendance marked!")
        input("Press Enter...")

    def _add_grade(self):
        student_id = self._get_student_selection()
        subject = ConsoleIO.get_input("Subject")
        grade = ConsoleIO.get_input("Grade (0-100)")

        self.add_grade_uc.execute(student_id, subject, grade, self.current_user)
        ConsoleIO.show_message("Grade added!")
        input("Press Enter...")

    def _view_analytics(self):
        student_id = self._get_student_selection()
        if student_id is None:  # Если нажали '0' для отмены
            return

        avg = self.grade_service.get_student_average(student_id)
        attn = self.attn_service.get_attendance_percentage(student_id)
        status = self.grade_service.get_performance_status(student_id)

        print("\n--- ANALYTICS ---")
        print(f"Average Grade: {avg:.2f}")
        print(f"Attendance: {attn:.1f}%")
        print(f"Academic Status: {status}")
        input("\nPress Enter...")
