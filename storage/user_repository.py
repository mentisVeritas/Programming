import json
import os
from domain.admin import Admin
from domain.teacher import Teacher
from domain.student import Student

class UserRepository:
    def __init__(self, file_path="data/users.json"):
        self.file_path = file_path

    def _load_raw_data(self):
        if not os.path.exists(self.file_path):
            return []
        with open(self.file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_by_id(self, user_id):
        users = self.get_all()
        for u in users:
            # Сравниваем как строки, так как ввод из консоли всегда строка
            if str(u.id) == str(user_id):
                return u
        return None

    def get_all(self):
        raw_data = self._load_raw_data()
        users = []
        for item in raw_data:
            # Выбираем класс в зависимости от роли (Фабричный метод)
            if item['role'] == "Admin":
                user = Admin(item['id'], item['username'], item['password'], item['full_name'])
            elif item['role'] == "Teacher":
                user = Teacher(item['id'], item['username'], item['password'], item['full_name'])
            else:
                user = Student(item['id'], item['username'], item['password'], item['full_name'])
            users.append(user)
        return users

    def find_by_username(self, username):
        users = self.get_all()
        for u in users:
            if u.username == username:
                return u
        return None

    def save_all(self, users):
        data = [u.to_dict() for u in users]
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def add(self, user):
        users = self.get_all()
        users.append(user)
        self.save_all(users)