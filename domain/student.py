from .user import User

class Student(User):
    def __init__(self, user_id, username, password_hash, full_name, 
                 group_id=None, needs_password_change=False):
        # Поддержка обоих форматов: хеш или обычный пароль (не хешируем автоматически)
        super().__init__(user_id, username, password_hash, full_name, "Student",
                        group_id=group_id, needs_password_change=needs_password_change)

    def get_dashboard_data(self):
        return f"Student Profile: {self.full_name} | View Grades & Attendance"