from domain.attendance_record import AttendanceRecord
from common.decorators.log_action import log_action

class MarkAttendanceUseCase:
    def __init__(self, attendance_repo):
        self.attendance_repo = attendance_repo
        self.current_user = None

    @log_action
    def execute(self, student_id, date, status, teacher):
        self.current_user = teacher
        record = AttendanceRecord(student_id, date, status, teacher.id)
        self.attendance_repo.add(record)
        return True