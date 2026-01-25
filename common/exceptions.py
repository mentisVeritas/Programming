class AppError(Exception):
    """Базовая ошибка приложения"""
    pass

class AuthenticationError(AppError):
    """Ошибка входа (неверный логин/пароль)"""
    pass

class AccessDeniedError(AppError):
    """Ошибка доступа (нет прав)"""
    def __init__(self, message="Доступ запрещен"):
        self.message = message
        super().__init__(self.message)

class EntityNotFoundError(AppError):
    """Когда что-то не нашли в базе (юзера или оценку)"""
    pass