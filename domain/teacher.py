from .user import User

class Teacher(User):
    def __init__(self, user_id, username, password, full_name):
        super().__init__(user_id, username, password, full_name, "Teacher")

    def get_dashboard_data(self):
        return f"Teacher Workspace: {self.full_name} | Manage Grades & Attendance"