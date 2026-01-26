import json
import os
from domain.grade_record import GradeRecord

class GradeRepository:
    def __init__(self, file_path="data/grades.json"):
        self.file_path = file_path

    def get_all(self):
        if not os.path.exists(self.file_path): return []
        with open(self.file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return [GradeRecord(**item) for item in data]

    def add(self, grade_record):
        records = self.get_all()
        records.append(grade_record)
        self._save(records)

    def get_by_student(self, student_id):
        # Приводим к строке для сравнения (в JSON хранится как строка)
        student_id_str = str(student_id)
        all_grades = self.get_all()
        return [g for g in all_grades if str(g.student_id) == student_id_str]

    def _save(self, records):
        data = [r.to_dict() for r in records]
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)