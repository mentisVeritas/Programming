class AppError(Exception):
    """Базовая ошибка приложения"""
    pass

class AuthenticationError(AppError):
    """Ошибка входа (неверный логин/пароль)"""
    pass

class AccessDeniedError(AppError):
    """Ошибка доступа (нет прав)"""
    pass

class EntityNotFoundError(AppError):
    """Когда что-то не нашли в базе (юзера или оценку)"""
    pass