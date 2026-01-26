class AppError(Exception):
    """Базовая ошибка приложения"""
    pass

class AuthenticationError(AppError):
    """Ошибка входа (неверный логин/пароль)"""
    pass

class AccessDeniedError(AppError):
    """Kirish xatosi (huquq yo'q)"""
    def __init__(self, message="Kirish taqiqlangan"):
        self.message = message
        super().__init__(self.message)

class EntityNotFoundError(AppError):
    """Когда что-то не нашли в базе (юзера или оценку)"""
    pass