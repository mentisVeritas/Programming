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
            # Поддержка старого формата (password) и нового (password_hash)
            # Если есть password_hash - используем его, иначе password (для обратной совместимости)
            password_hash = item.get('password_hash') or item.get('password', '')
            needs_change = item.get('needs_password_change', False)
            
            # Выбираем класс в зависимости от роли (Фабричный метод)
            if item['role'] == "Admin":
                user = Admin(item['id'], item['username'], password_hash, 
                           item['full_name'], needs_change)
            elif item['role'] == "Teacher":
                user = Teacher(item['id'], item['username'], password_hash, 
                            item['full_name'],
                            item.get('assigned_subjects', []),
                            item.get('assigned_groups', []),
                            needs_change)
            else:
                user = Student(item['id'], item['username'], password_hash, 
                            item['full_name'],
                            item.get('group_id'),
                            needs_change)
            users.append(user)
        return users

    def find_by_username(self, username):
        users = self.get_all()
        for u in users:
            if u.username == username:
                return u
        return None

    def _clean_unicode(self, obj):
        """Очищает объект от проблемных Unicode символов (суррогатных пар)"""
        if isinstance(obj, dict):
            return {k: self._clean_unicode(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._clean_unicode(item) for item in obj]
        elif isinstance(obj, str):
            try:
                # Пытаемся закодировать и декодировать строку, чтобы убрать суррогатные пары
                return obj.encode('utf-8', errors='replace').decode('utf-8')
            except (UnicodeEncodeError, UnicodeDecodeError):
                return obj.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')
        else:
            return obj

    def save_all(self, users):
        data = [u.to_dict() for u in users]
        # Очищаем данные от проблемных Unicode символов
        data = self._clean_unicode(data)
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def add(self, user):
        users = self.get_all()
        users.append(user)
        self.save_all(users)

    def delete(self, user_id):
        """Удаляет пользователя по ID"""
        users = self.get_all()
        # Сохраняем всех, кроме того, чей ID совпал
        users = [u for u in users if str(u.id) != str(user_id)]
        self.save_all(users)

    def update_password(self, user_id, new_password, needs_change=False):
        """Обновляет пароль пользователя (хешируется автоматически)"""
        from domain.user import User
        password_hash = User.hash_password(new_password)
        
        raw_data = self._load_raw_data()
        for item in raw_data:
            if str(item['id']) == str(user_id):
                item['password_hash'] = password_hash
                # Удаляем старое поле password, если есть
                if 'password' in item:
                    del item['password']
                item['needs_password_change'] = needs_change
                break

        # Очищаем данные от проблемных Unicode символов
        raw_data = self._clean_unicode(raw_data)
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(raw_data, f, indent=4, ensure_ascii=False)
        
        # Обновляем объект пользователя в памяти, если он там есть
        user = self.get_by_id(user_id)
        if user:
            user.set_password(new_password, needs_change)

    def update(self, user):
        """Обновляет данные пользователя (включая смену роли)"""
        raw_data = self._load_raw_data()
        for item in raw_data:
            if str(item['id']) == str(user.id):
                # Обновляем все поля из to_dict()
                updated_dict = user.to_dict()
                # Сохраняем все поля, включая role
                item.update(updated_dict)
                # Убеждаемся, что role обновлен
                item['role'] = user.role
                break
        
        # Очищаем данные от проблемных Unicode символов
        raw_data = self._clean_unicode(raw_data)
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(raw_data, f, indent=4, ensure_ascii=False)