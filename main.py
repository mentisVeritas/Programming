import sys
from storage.user_repository import UserRepository
from storage.grade_repository import GradeRepository
from storage.attendance_repository import AttendanceRepository
from storage.group_repository import GroupRepository
from storage.subject_repository import SubjectRepository
from storage.announcement_repository import AnnouncementRepository

from services.auth_service import AuthService
from services.grade_service import GradeService
from services.attendance_service import AttendanceService
from services.report_service import ReportService

from use_cases.auth.login_user import LoginUserUseCase
from use_cases.grades.add_grade import AddGradeUseCase
from use_cases.attendance.mark_attendance import MarkAttendanceUseCase

from controllers.auth_controller import AuthController
from controllers.teacher_controller import TeacherController
from controllers.admin_controller import AdminController
from controllers.student_controller import StudentController

from ui.console_io import ConsoleIO
from ui.menu_renderer import MenuRenderer


class Application:
    def __init__(self):
        # 1. Слой данных (Repositories)
        self.user_repo = UserRepository()
        self.grade_repo = GradeRepository()
        self.attn_repo = AttendanceRepository()
        self.group_repo = GroupRepository()
        self.subject_repo = SubjectRepository()
        self.announcement_repo = AnnouncementRepository()

        # 2. Слой сервисов (Services)
        self.auth_service = AuthService(self.user_repo)
        self.grade_service = GradeService(self.grade_repo)
        self.attn_service = AttendanceService(self.attn_repo)
        self.report_service = ReportService()

        # 3. Use Cases
        self.login_use_case = LoginUserUseCase(self.auth_service)
        self.add_grade_uc = AddGradeUseCase(self.grade_repo)
        self.mark_attn_uc = MarkAttendanceUseCase(self.attn_repo)

        # 4. Контроллеры
        self.auth_controller = AuthController(self.login_use_case, self.user_repo)

        self.teacher_controller = TeacherController(
            self.user_repo, self.add_grade_uc, self.mark_attn_uc,
            self.grade_service, self.attn_service, self.grade_repo,
            self.attn_repo, self.report_service, self.group_repo, self.subject_repo
        )

        self.admin_controller = AdminController(
            self.user_repo, self.report_service, self.grade_repo,
            self.group_repo, self.subject_repo, self.announcement_repo
        )

        self.student_controller = StudentController(
            self.grade_repo, self.attn_repo,
            self.grade_service, self.attn_service, self.report_service
        )

        self.current_user = None

    def run(self):
        while True:
            if not self.current_user:
                self.current_user = self.auth_controller.login()
                if self.current_user:
                    # Показываем доску объявлений после успешного входа
                    self._show_notice_board()
            else:
                ConsoleIO.clear_screen()
                MenuRenderer.show_main_menu(self.current_user)
                choice = ConsoleIO.get_input("Variantni tanlang").upper()

                if choice == "0":
                    self.current_user = None
                    ConsoleIO.show_status("Chiqish muvaffaqiyatli amalga oshirildi.", "info")
                    input("  Enter tugmasini bosing...")
                elif choice == "E":
                    ConsoleIO.show_status("Xayr!", "info")
                    sys.exit()
                else:
                    self.handle_menu_choice(choice)

    def _show_notice_board(self):
        """E'lonlar doskasini ko'rsatadi"""
        announcements = self.announcement_repo.get_latest(limit=3)
        if announcements:
            ConsoleIO.show_notice_board(announcements)
            input("  Davom etish uchun Enter tugmasini bosing...")

    def handle_menu_choice(self, choice):
        if choice == "1":
            if self.current_user.role == "Admin":
                self.admin_controller.run_admin_menu(user=self.current_user)
            elif self.current_user.role == "Teacher":
                self.teacher_controller.run_teacher_menu(user=self.current_user)
            elif self.current_user.role == "Student":
                self.student_controller.run_student_menu(user=self.current_user)
        else:
            ConsoleIO.show_error(f"Noto'g'ri variant '{choice}'.")
            input("Enter tugmasini bosing...")


if __name__ == "__main__":
    app = Application()
    app.run()