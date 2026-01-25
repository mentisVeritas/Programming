class GradeRecord:
    def __init__(self, student_id, subject, grade, teacher_id, date=None):
        self.student_id = student_id
        self.subject = subject
        self.grade = grade
        self.teacher_id = teacher_id
        import datetime
        self.date = date or datetime.datetime.now().strftime("%Y-%m-%d")

    def to_dict(self):
        return self.__dict__