from abc import ABC, abstractmethod

class User(ABC):
    def __init__(self, user_id, username, password, full_name, role):
        self.id = user_id
        self.username = username
        self.__password = password  # Инкапсуляция: приватное поле
        self.full_name = full_name
        self.role = role

    def check_password(self, raw_password):
        """Проверка пароля без прямого доступа к полю"""
        return self.__password == raw_password

    @abstractmethod
    def get_dashboard_data(self):
        """Полиморфизм: каждый тип юзера возвращает свои данные для меню"""
        pass

    def to_dict(self):
        """Для сохранения в JSON"""
        return {
            "id": self.id,
            "username": self.username,
            "password": self.__password,
            "full_name": self.full_name,
            "role": self.role
        }