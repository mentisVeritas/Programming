# services/auth_service.py
from common.exceptions import AuthenticationError


class AuthService:
    def __init__(self, user_repo):
        """
        Сервис отвечает за чистую логику проверки данных.
        Он не знает о консоли или JSON файлах напрямую,
        он работает с репозиторием.
        """
        self.user_repo = user_repo

    def authenticate(self, username, password):
        # Ищем пользователя через репозиторий
        user = self.user_repo.find_by_username(username)

        # Проверяем пароль (используем метод объекта User для инкапсуляции)
        if user and user.check_password(password):
            return user

        # Если не нашли или пароль не совпал — кидаем кастомную ошибку
        raise AuthenticationError("Неверное имя пользователя или пароль!")