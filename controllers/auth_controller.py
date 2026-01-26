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
            ConsoleIO.show_header("Kirish tizimi")

            username = ConsoleIO.get_input("Foydalanuvchi nomi")
            password = ConsoleIO.get_input("Parol")

            try:
                user = self.login_use_case.execute(username, password)
                
                # Parol o'zgartirish talab qilinadi
                if user.needs_password_change:
                    ConsoleIO.show_critical("Parol o'zgartirish talab qilinadi!")
                    ConsoleIO.show_warning("Sizning parolingiz administrator tomonidan qayta tiklandi. Hozir o'zgartirishingiz kerak.")
                    
                    new_password = None
                    while True:
                        new_password = ConsoleIO.get_input("Yangi parol kiriting")
                        confirm_password = ConsoleIO.get_input("Yangi parolni tasdiqlang")
                        
                        if new_password != confirm_password:
                            ConsoleIO.show_error("Parollar mos kelmaydi! Qayta urinib ko'ring.")
                            continue
                        
                        if len(new_password) < 3:
                            ConsoleIO.show_error("Parol kamida 3 ta belgidan iborat bo'lishi kerak.")
                            continue
                        
                        break
                    
                    # Parolni yangilash va flagni olib tashlash
                    self.user_repo.update_password(user.id, new_password, needs_change=False)
                    user.set_password(new_password, needs_change=False)
                    ConsoleIO.show_message("Parol muvaffaqiyatli o'zgartirildi!")
                    input("\n  Davom etish uchun Enter tugmasini bosing...")
                
                ConsoleIO.show_status(f"Xush kelibsiz, {user.full_name}!", "ok")
                input("\n  Davom etish uchun Enter tugmasini bosing...")
                return user
                
            except AuthenticationError as e:
                ConsoleIO.show_status(str(e), "error")
                input("\n  Qayta urinish uchun Enter tugmasini bosing...")
                return None