import json
import os
from domain.subject import Subject

class SubjectRepository:
    def __init__(self, file_path="data/subjects.json"):
        self.file_path = file_path

    def _load_raw_data(self):
        if not os.path.exists(self.file_path):
            return []
        with open(self.file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_all(self):
        raw_data = self._load_raw_data()
        return [Subject(**item) for item in raw_data]

    def get_by_id(self, subject_id):
        subjects = self.get_all()
        for s in subjects:
            if str(s.id) == str(subject_id):
                return s
        return None

    def save_all(self, subjects):
        data = [s.to_dict() for s in subjects]
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def add(self, subject):
        subjects = self.get_all()
        subjects.append(subject)
        self.save_all(subjects)

    def delete(self, subject_id):
        subjects = self.get_all()
        subjects = [s for s in subjects if str(s.id) != str(subject_id)]
        self.save_all(subjects)

    def update(self, subject):
        subjects = self.get_all()
        for i, s in enumerate(subjects):
            if str(s.id) == str(subject.id):
                subjects[i] = subject
                break
        self.save_all(subjects)
