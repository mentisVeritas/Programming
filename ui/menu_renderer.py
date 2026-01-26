# ui/menu_renderer.py
class MenuRenderer:
    @staticmethod
    def show_main_menu(user):
        from ui.console_io import ConsoleIO
        role_names = {"Admin": "Administrator", "Teacher": "O'qituvchi", "Student": "Talaba"}
        role_name = role_names.get(user.role, user.role)
        ConsoleIO.show_header(f"║ ASOSIY MENYU - {role_name.upper()} ║")
        print(f"Kirish amalga oshirildi sifatida: {user.full_name}")
        print("-" * 50)
        print(f"1. {role_name} ish maydoniga kirish")
        print("0. Chiqish")
        print("E. Dasturni yakunlash")
        print("-" * 50)