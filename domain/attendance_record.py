class AttendanceRecord:
    def __init__(self, student_id, date, status, teacher_id=None):
        self.student_id = student_id
        self.date = date
        self.status = status  # "Present" or "Absent"
        self.teacher_id = teacher_id

    def to_dict(self):
        result = self.__dict__.copy()
        # Удаляем teacher_id из словаря, если он None (для обратной совместимости)
        if result.get('teacher_id') is None:
            result.pop('teacher_id', None)
        return result