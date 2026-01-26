import datetime


def log_action(func=None, action_description=None):
    """
    Foydalanuvchi harakatlarini loglash uchun dekorator.
    
    Foydalanish:
    @log_action  # Asosiy loglash
    @log_action(action_description="Foydalanuvchilar ro'yxatini ko'rish")  # Tavsif bilan
    """
    def decorator(f):
        def wrapper(*args, **kwargs):
            # 1. Funksiyani o'zi bajariladi
            result = f(*args, **kwargs)

            # 2. Funksiya bajarilgandan KEYIN foydalanuvchi nomini aniqlashga harakat qilamiz
            user_name = "Noma'lum"

            # Foydalanuvchi obyekti argumentlarda (kwargs) bor yoki yo'qligini tekshiramiz
            user_obj = kwargs.get('user')

            # Agar kwargs da yo'q bo'lsa, ikkinchi argumentni (args[1]) tekshiramiz - ko'pincha bu user
            if not user_obj and len(args) > 1:
                potential_user = args[1]
                if hasattr(potential_user, 'username'):
                    user_obj = potential_user

            # Agar kwargs da yo'q bo'lsa, funksiya natijasi User obyekti ekanligini tekshiramiz (login uchun)
            if not user_obj and hasattr(result, 'username') and result:
                user_obj = result

            # Agar hali ham yo'q bo'lsa, self (args[0]) ni tekshiramiz, ehtimol u yerda current_user saqlangan
            # Avval funksiya bajarilgandan KEYIN tekshiramiz (LoginUserUseCase uchun)
            if not user_obj and args and hasattr(args[0], 'current_user'):
                user_obj = args[0].current_user
            
            # Shuningdek, user self dan keyin birinchi argument sifatida uzatilgan bo'lishi mumkin
            if not user_obj and len(args) > 1:
                potential_user = args[1]
                if hasattr(potential_user, 'username'):
                    user_obj = potential_user

            if user_obj and hasattr(user_obj, 'username'):
                user_name = user_obj.username

            # 3. Harakat tavsifini aniqlaymiz
            # Agar tavsif uzatilgan bo'lsa, uni ishlatamiz
            if action_description:
                action_name = action_description
            else:
                # Aks holda funksiya nomidan tushunarli tavsif yaratamiz
                func_name = f.__name__
                # Pastki chiziqlarni olib tashlaymiz va birinchi harflarni katta qilamiz
                action_name = func_name.replace('_', ' ').title()
                
                # Mashhur harakatlar uchun maxsus tarjimalar
                action_translations = {
                    "_view_users": "Foydalanuvchilar ro'yxatini ko'rish",
                    "_register_user": "Yangi foydalanuvchini ro'yxatdan o'tkazish",
                    "_edit_user": "Foydalanuvchini tahrirlash",
                    "_delete_user": "Foydalanuvchini o'chirish",
                    "_reset_password": "Foydalanuvchi parolini qayta tiklash",
                    "_database_backup": "Ma'lumotlar bazasining zaxira nusxasini yaratish",
                    "_migrate_passwords": "Parollarni xeshli formatga o'tkazish",
                    "_manage_users": "Foydalanuvchilarni boshqarish menyusi ochildi",
                    "_manage_groups": "Guruhlarni boshqarish menyusi ochildi",
                    "_manage_subjects": "Fanlarni boshqarish menyusi ochildi",
                    "_manage_curriculum": "O'quv rejalarini boshqarish menyusi ochildi",
                    "_manage_notice_board": "E'lonlar doskasini boshqarish menyusi ochildi",
                    "_global_stats": "Global statistikani ko'rish",
                    "_view_logs": "Tizim loglarini ko'rish",
                    "_mark_attendance": "Davomatni belgilash",
                    "_add_grade": "Baho qo'shish",
                    "_bulk_mark_attendance": "Guruh davomatini ommaviy belgilash",
                    "execute": "Tizimga kirish"
                }
                
                if func_name in action_translations:
                    action_name = action_translations[func_name]
                elif func_name.startswith('_'):
                    # Maxsus metodlar uchun pastki chiziqni olib tashlaymiz va tarjiramiz
                    action_name = action_translations.get(func_name, func_name.replace('_', ' ').title())

            # 4. Faylga yozamiz
            with open("logs.txt", "a", encoding="utf-8") as log_file:
                time_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                log_file.write(f"[{time_str}] User: {user_name} | Action: {action_name}\n")

            return result

        return wrapper
    
    # @log_action va @log_action(description="...") shaklida chaqirishni qo'llab-quvvatlash
    if func is None:
        return decorator
    else:
        return decorator(func)