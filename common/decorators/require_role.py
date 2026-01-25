from common.exceptions import AccessDeniedError


def require_role(allowed_roles):
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Ищем пользователя в аргументах
            user = None

            # 1. Проверяем, передан ли user как именованный аргумент (user=...)
            if 'user' in kwargs:
                user = kwargs['user']
            # 2. Проверяем второй аргумент (args[1]), так как args[0] - это обычно self
            elif len(args) > 1:
                user = args[1]
            # 3. Если ничего не нашли, проверяем поле current_user в объекте (self.current_user)
            elif hasattr(args[0], 'current_user'):
                user = args[0].current_user

            if not user or user.role not in allowed_roles:
                found_role = user.role if user else "Гость"
                role_names = {"Admin": "Администратор", "Teacher": "Учитель", "Student": "Студент"}
                found_role_name = role_names.get(found_role, found_role)
                required_roles = [role_names.get(r, r) for r in allowed_roles]
                raise AccessDeniedError(f"Доступ запрещен для роли: {found_role_name}. Требуется: {', '.join(required_roles)}")

            return func(*args, **kwargs)

        return wrapper

    return decorator