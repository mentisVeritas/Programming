from domain.grade_record import GradeRecord
from common.decorators.log_action import log_action

class AddGradeUseCase:
    def __init__(self, grade_repo):
        self.grade_repo = grade_repo
        self.current_user = None

    @log_action
    def execute(self, student_id, subject, grade, teacher):
        self.current_user = teacher
        new_record = GradeRecord(student_id, subject, grade, teacher.id)
        self.grade_repo.add(new_record)
        return True