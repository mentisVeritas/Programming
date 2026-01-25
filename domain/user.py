from abc import ABC, abstractmethod
import hashlib

class User(ABC):
    def __init__(self, user_id, username, password_hash, full_name, role, 
                 group_id=None, assigned_subjects=None, assigned_groups=None, 
                 needs_password_change=False):
        self.id = user_id
        self.username = username
        # Поддержка обоих форматов: хеш (64 символа) или обычный пароль
        self.__password_hash = password_hash
        self.full_name = full_name
        self.role = role
        self.group_id = group_id  # Для студентов: ID группы
        self.assigned_subjects = assigned_subjects or []  # Для учителей: список ID предметов
        self.assigned_groups = assigned_groups or []  # Для учителей: список ID групп
        self.needs_password_change = needs_password_change  # Флаг принудительной смены пароля
    
    def is_password_hashed(self):
        """Проверяет, является ли пароль хешированным"""
        return len(self.__password_hash) == 64

    @staticmethod
    def hash_password(password):
        """Хеширование пароля SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()

    def check_password(self, raw_password):
        """Проверка пароля: поддерживает и хешированные, и обычные пароли"""
        # Если пароль в базе - это хеш (64 символа для SHA-256), проверяем через хеш
        if len(self.__password_hash) == 64:
            password_hash = self.hash_password(raw_password)
            return self.__password_hash == password_hash
        else:
            # Если пароль короткий (не хеш), проверяем напрямую (для обратной совместимости)
            return self.__password_hash == raw_password

    def set_password(self, new_password, needs_change=False):
        """Установка нового пароля (хешируется автоматически)"""
        self.__password_hash = self.hash_password(new_password)
        self.needs_password_change = needs_change

    def get_password_hash(self):
        """Получение хеша пароля (для сохранения в JSON)"""
        return self.__password_hash

    @abstractmethod
    def get_dashboard_data(self):
        """Полиморфизм: каждый тип юзера возвращает свои данные для меню"""
        pass

    def to_dict(self):
        """Для сохранения в JSON"""
        result = {
            "id": self.id,
            "username": self.username,
            "password_hash": self.__password_hash,  # Может быть хеш или обычный пароль
            "full_name": self.full_name,
            "role": self.role,
            "needs_password_change": self.needs_password_change
        }
        
        # Добавляем поля в зависимости от роли
        if self.role == "Student" and self.group_id:
            result["group_id"] = self.group_id
        elif self.role == "Teacher":
            if self.assigned_subjects:
                result["assigned_subjects"] = self.assigned_subjects
            if self.assigned_groups:
                result["assigned_groups"] = self.assigned_groups
        
        return result