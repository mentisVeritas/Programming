# ui/menu_renderer.py
class MenuRenderer:
    @staticmethod
    def show_main_menu(user):
        from ui.console_io import ConsoleIO
        role_names = {"Admin": "Администратор", "Teacher": "Учитель", "Student": "Студент"}
        role_name = role_names.get(user.role, user.role)
        ConsoleIO.show_header(f"║ ГЛАВНОЕ МЕНЮ - {role_name.upper()} ║")
        print(f"Вход выполнен как: {user.full_name}")
        print("-" * 50)
        print(f"1. Войти в рабочую область {role_name.lower()}а")
        print("0. Выйти")
        print("E. Завершить программу")
        print("-" * 50)