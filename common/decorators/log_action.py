import datetime


def log_action(func):
    def wrapper(*args, **kwargs):
        # args[0] обычно это self в методах классов
        user = "Unknown"
        # Пытаемся достать имя пользователя из контекста, если это метод класса
        try:
            if hasattr(args[0], 'current_user') and args[0].current_user:
                user = args[0].current_user.username
        except:
            pass

        result = func(*args, **kwargs)

        with open("logs.txt", "a", encoding="utf-8") as f:
            time_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{time_str}] User: {user} | Action: {func.__name__}\n")

        return result

    return wrapper