from common.exceptions import AccessDeniedError


def require_role(allowed_roles):
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Предполагаем, что первым аргументом в контроллер/сервис
            # передается объект пользователя или он есть в self
            user = kwargs.get('user') or (args[0].current_user if hasattr(args[0], 'current_user') else None)

            if not user or user.role not in allowed_roles:
                raise AccessDeniedError(f"Access denied for role: {user.role if user else 'Guest'}")

            return func(*args, **kwargs)

        return wrapper

    return decorator