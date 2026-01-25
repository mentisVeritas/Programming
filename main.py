import sys
from storage.user_repository import UserRepository
from services.auth_service import AuthService
from use_cases.auth.login_user import LoginUserUseCase
from controllers.auth_controller import AuthController
from ui.console_io import ConsoleIO
from ui.menu_renderer import MenuRenderer
from storage.grade_repository import GradeRepository
from storage.attendance_repository import AttendanceRepository
from services.grade_service import GradeService
from services.attendance_service import AttendanceService
from use_cases.grades.add_grade import AddGradeUseCase
from use_cases.attendance.mark_attendance import MarkAttendanceUseCase
from controllers.teacher_controller import TeacherController




class Application:
    def __init__(self):
        # 1. Инициализация слоя данных (Storage)
        self.user_repo = UserRepository()

        # 2. Инициализация сервисов (Services)
        self.auth_service = AuthService(self.user_repo)

        # 3. Инициализация сценариев (Use Cases)
        self.login_use_case = LoginUserUseCase(self.auth_service)

        # 4. Инициализация контроллеров (Controllers)
        self.auth_controller = AuthController(self.login_use_case)

        self.current_user = None

        # Репозитории
        self.grade_repo = GradeRepository()
        self.attn_repo = AttendanceRepository()

        # Сервисы
        self.grade_service = GradeService(self.grade_repo)
        self.attn_service = AttendanceService(self.attn_repo)

        # Use Cases
        self.add_grade_uc = AddGradeUseCase(self.grade_repo)
        self.mark_attn_uc = MarkAttendanceUseCase(self.attn_repo)

        # Контроллер
        self.teacher_controller = TeacherController(
            self.user_repo, self.add_grade_uc, self.mark_attn_uc,
            self.grade_service, self.attn_service
        )

    def run(self):
        ConsoleIO.clear_screen()
        ConsoleIO.show_header("Student Management System")

        while True:
            if not self.current_user:
                # Если никто не вошел, показываем экран логина
                self.current_user = self.auth_controller.login()
            else:
                # Если вошли, показываем меню роли
                MenuRenderer.show_main_menu(self.current_user)
                choice = ConsoleIO.get_input("Select an option").upper()

                if choice == "0":
                    self.current_user = None
                    ConsoleIO.show_message("Logged out successfully.")
                elif choice == "E":
                    ConsoleIO.show_message("Goodbye!")
                    sys.exit()
                else:
                    self.handle_menu_choice(choice)

    def handle_menu_choice(self, choice):
        # Строгая проверка: только если нажали "1", пускаем в Workspace
        if choice == "1":
            if self.current_user.role == "Teacher":
                self.teacher_controller.run_teacher_menu(user=self.current_user)
            elif self.current_user.role == "Student":
                self.student_controller.run_student_menu(user=self.current_user)
            elif self.current_user.role == "Admin":
                self.admin_controller.run_admin_menu(user=self.current_user)
        else:
            # Если ввели "2", "3", "привет", срабатывает этот блок
            ConsoleIO.show_error(f"Invalid option '{choice}'. Please select 1, 0 or E.")
            input("Press Enter to continue...")

if __name__ == "__main__":
    app = Application()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\nProgram terminated by user.")
        sys.exit()