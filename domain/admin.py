from .user import User

class Admin(User):
    def __init__(self, user_id, username, password_hash, full_name, needs_password_change=False):
        # Поддержка обоих форматов: хеш или обычный пароль (не хешируем автоматически)
        super().__init__(user_id, username, password_hash, full_name, "Admin", 
                        needs_password_change=needs_password_change)

    def get_dashboard_data(self):
        return f"Admin Panel: {self.full_name} | System Logs & User Management"