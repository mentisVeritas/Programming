from .user import User

class Student(User):
    def __init__(self, user_id, username, password, full_name):
        super().__init__(user_id, username, password, full_name, "Student")

    def get_dashboard_data(self):
        return f"Student Profile: {self.full_name} | View Grades & Attendance"