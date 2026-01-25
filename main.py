import sys
from storage.user_repository import UserRepository
from services.auth_service import AuthService
from use_cases.auth.login_user import LoginUserUseCase
from controllers.auth_controller import AuthController
from ui.console_io import ConsoleIO
from ui.menu_renderer import MenuRenderer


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
        """
        Здесь будет маршрутизация действий в зависимости от роли.
        Пока сделаем заглушку, так как контроллеры Teacher/Admin в процессе.
        """
        ConsoleIO.show_message(f"Action '{choice}' selected. (Functionality coming soon...)")
        input("\nPress Enter to continue...")
        ConsoleIO.clear_screen()


if __name__ == "__main__":
    app = Application()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\nProgram terminated by user.")
        sys.exit()