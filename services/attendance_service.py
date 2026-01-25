class AttendanceService:
    def __init__(self, attendance_repo):
        self.attendance_repo = attendance_repo

    def get_attendance_percentage(self, student_id):
        records = self.attendance_repo.get_by_student(student_id)
        if not records:
            return 100.0
        present = sum(1 for r in records if r.status == "Present")
        return (present / len(records)) * 100