from .user import User

class Teacher(User):
    def __init__(self, user_id, username, password_hash, full_name, 
                 assigned_subjects=None, assigned_groups=None, needs_password_change=False):
        # Поддержка обоих форматов: хеш или обычный пароль (не хешируем автоматически)
        super().__init__(user_id, username, password_hash, full_name, "Teacher",
                        assigned_subjects=assigned_subjects or [],
                        assigned_groups=assigned_groups or [],
                        needs_password_change=needs_password_change)

    def get_dashboard_data(self):
        return f"Teacher Workspace: {self.full_name} | Manage Grades & Attendance"