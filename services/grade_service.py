class GradeService:
    def __init__(self, grade_repo):
        self.grade_repo = grade_repo

    def get_student_average(self, student_id):
        grades = self.grade_repo.get_by_student(student_id)
        if not grades:
            return 0.0
        return sum(float(g.grade) for g in grades) / len(grades)

    def get_performance_status(self, student_id):
        avg = self.get_student_average(student_id)
        if avg < 40: return "At Risk"
        if avg < 60: return "Satisfactory"
        return "Excellent"