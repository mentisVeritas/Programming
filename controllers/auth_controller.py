from ui.console_io import ConsoleIO
from common.exceptions import AuthenticationError
from domain.user import User


class AuthController:
    def __init__(self, login_use_case, user_repo):
        self.login_use_case = login_use_case
        self.user_repo = user_repo

    def login(self):
        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("Система входа")

            username = ConsoleIO.get_input("Имя пользователя")
            password = ConsoleIO.get_input("Пароль")

            try:
                user = self.login_use_case.execute(username, password)
                
                # Проверка принудительной смены пароля
                if user.needs_password_change:
                    ConsoleIO.show_critical("Требуется смена пароля!")
                    ConsoleIO.show_warning("Ваш пароль был сброшен администратором. Вы должны изменить его сейчас.")
                    
                    new_password = None
                    while True:
                        new_password = ConsoleIO.get_input("Введите новый пароль")
                        confirm_password = ConsoleIO.get_input("Подтвердите новый пароль")
                        
                        if new_password != confirm_password:
                            ConsoleIO.show_error("Пароли не совпадают! Попробуйте снова.")
                            continue
                        
                        if len(new_password) < 3:
                            ConsoleIO.show_error("Пароль должен содержать минимум 3 символа.")
                            continue
                        
                        break
                    
                    # Обновляем пароль и снимаем флаг
                    self.user_repo.update_password(user.id, new_password, needs_change=False)
                    user.set_password(new_password, needs_change=False)
                    ConsoleIO.show_message("Пароль успешно изменен!")
                    input("\n  Нажмите Enter для продолжения...")
                
                ConsoleIO.show_status(f"Добро пожаловать, {user.full_name}!", "ok")
                input("\n  Нажмите Enter для продолжения...")
                return user
                
            except AuthenticationError as e:
                ConsoleIO.show_status(str(e), "error")
                input("\n  Нажмите Enter, чтобы попробовать снова...")
                return None