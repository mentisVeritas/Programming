# ui/menu_renderer.py
class MenuRenderer:
    @staticmethod
    def show_main_menu(user):
        print(f"\n" + "="*30)
        print(f"  MAIN MENU - {user.role.upper()}")
        print("="*30)
        print(f"Logged in as: {user.full_name}")
        print("-" * 30)
        print(f"1. Enter {user.role} Workspace") # Одна кнопка для входа в профиль
        print("0. Logout")
        print("E. Exit Program")
        print("-" * 30)