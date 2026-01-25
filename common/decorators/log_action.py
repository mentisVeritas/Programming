import datetime


def log_action(func=None, action_description=None):
    """
    Декоратор для логирования действий пользователей.
    
    Использование:
    @log_action  # Базовое логирование
    @log_action(action_description="Просмотр списка пользователей")  # С описанием
    """
    def decorator(f):
        def wrapper(*args, **kwargs):
            # 1. Выполняем саму функцию
            result = f(*args, **kwargs)

            # 2. Пытаемся определить имя пользователя ПОСЛЕ выполнения функции
            user_name = "Неизвестно"

            # Проверяем, есть ли объект пользователя в аргументах (kwargs)
            user_obj = kwargs.get('user')

            # Если нет в kwargs, проверяем второй аргумент (args[1]) - часто это user
            if not user_obj and len(args) > 1:
                potential_user = args[1]
                if hasattr(potential_user, 'username'):
                    user_obj = potential_user

            # Если нет в kwargs, проверяем, не является ли результат функции объектом User (для логина)
            if not user_obj and hasattr(result, 'username') and result:
                user_obj = result

            # Если все еще нет, проверяем self (args[0]), вдруг там сохранили current_user
            # Сначала проверяем ПОСЛЕ выполнения функции (для LoginUserUseCase)
            if not user_obj and args and hasattr(args[0], 'current_user'):
                user_obj = args[0].current_user
            
            # Также проверяем, может быть user был передан как первый аргумент после self
            if not user_obj and len(args) > 1:
                potential_user = args[1]
                if hasattr(potential_user, 'username'):
                    user_obj = potential_user

            if user_obj and hasattr(user_obj, 'username'):
                user_name = user_obj.username

            # 3. Определяем описание действия
            # Если передано описание, используем его
            if action_description:
                action_name = action_description
            else:
                # Иначе формируем понятное описание из имени функции
                func_name = f.__name__
                # Убираем подчеркивания и делаем заглавными первые буквы
                action_name = func_name.replace('_', ' ').title()
                
                # Специальные переводы для популярных действий
                action_translations = {
                    "_view_users": "Просмотр списка пользователей",
                    "_register_user": "Регистрация нового пользователя",
                    "_edit_user": "Редактирование пользователя",
                    "_delete_user": "Удаление пользователя",
                    "_reset_password": "Сброс пароля пользователя",
                    "_database_backup": "Создание резервной копии базы данных",
                    "_migrate_passwords": "Миграция паролей в хешированный формат",
                    "_manage_users": "Открыто меню управления пользователями",
                    "_manage_groups": "Открыто меню управления группами",
                    "_manage_subjects": "Открыто меню управления предметами",
                    "_manage_curriculum": "Открыто меню управления учебными планами",
                    "_manage_notice_board": "Открыто меню управления доской объявлений",
                    "_global_stats": "Просмотр глобальной статистики",
                    "_view_logs": "Просмотр системных логов",
                    "_mark_attendance": "Отметка посещаемости",
                    "_add_grade": "Добавление оценки",
                    "_bulk_mark_attendance": "Массовая отметка посещаемости",
                    "execute": "Вход в систему"
                }
                
                if func_name in action_translations:
                    action_name = action_translations[func_name]
                elif func_name.startswith('_'):
                    # Для приватных методов убираем подчеркивание и переводим
                    action_name = action_translations.get(func_name, func_name.replace('_', ' ').title())

            # 4. Записываем в файл
            with open("logs.txt", "a", encoding="utf-8") as log_file:
                time_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                log_file.write(f"[{time_str}] User: {user_name} | Action: {action_name}\n")

            return result

        return wrapper
    
    # Поддержка вызова как @log_action и @log_action(description="...")
    if func is None:
        return decorator
    else:
        return decorator(func)