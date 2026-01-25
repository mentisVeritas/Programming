from .user import User

class Admin(User):
    def __init__(self, user_id, username, password, full_name):
        super().__init__(user_id, username, password, full_name, "Admin")

    def get_dashboard_data(self):
        return f"Admin Panel: {self.full_name} | System Logs & User Management"