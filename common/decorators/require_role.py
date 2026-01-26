from common.exceptions import AccessDeniedError


def require_role(allowed_roles):
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Argumentlarda foydalanuvchini qidiramiz
            user = None

            # 1. User nomli argument sifatida uzatilgan yoki yo'qligini tekshiramiz (user=...)
            if 'user' in kwargs:
                user = kwargs['user']
            # 2. Ikkinchi argumentni (args[1]) tekshiramiz, chunki args[0] odatda self
            elif len(args) > 1:
                user = args[1]
            # 3. Agar hech narsa topilmasa, obyektdagi current_user maydonini tekshiramiz (self.current_user)
            elif hasattr(args[0], 'current_user'):
                user = args[0].current_user

            if not user or user.role not in allowed_roles:
                found_role = user.role if user else "Mehmon"
                role_names = {"Admin": "Administrator", "Teacher": "O'qituvchi", "Student": "Talaba"}
                found_role_name = role_names.get(found_role, found_role)
                required_roles = [role_names.get(r, r) for r in allowed_roles]
                raise AccessDeniedError(f"Rol uchun kirish taqiqlangan: {found_role_name}. Talab qilinadi: {', '.join(required_roles)}")

            return func(*args, **kwargs)

        return wrapper

    return decorator