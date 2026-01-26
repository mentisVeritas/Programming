import json
import os
from domain.attendance_record import AttendanceRecord

class AttendanceRepository:
    def __init__(self, file_path="data/attendance.json"):
        self.file_path = file_path

    def get_all(self):
        if not os.path.exists(self.file_path): return []
        with open(self.file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            records = []
            for item in data:
                # Для обратной совместимости: если teacher_id нет, используем None
                if 'teacher_id' not in item:
                    item['teacher_id'] = None
                records.append(AttendanceRecord(**item))
            return records

    def add(self, record):
        records = self.get_all()
        records.append(record)
        self._save(records)

    def get_by_student(self, student_id):
        # Приводим к строке для сравнения (в JSON хранится как строка)
        student_id_str = str(student_id)
        return [r for r in self.get_all() if str(r.student_id) == student_id_str]

    def _save(self, records):
        data = [r.to_dict() for r in records]
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)