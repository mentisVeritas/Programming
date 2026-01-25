class AttendanceRecord:
    def __init__(self, student_id, date, status, teacher_id):
        self.student_id = student_id
        self.date = date
        self.status = status  # "Present" or "Absent"
        self.teacher_id = teacher_id

    def to_dict(self):
        return self.__dict__