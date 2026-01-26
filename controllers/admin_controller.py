from ui.console_io import ConsoleIO
from common.decorators.require_role import require_role
from common.decorators.log_action import log_action
from common.validators import Validator
from domain.admin import Admin
from domain.teacher import Teacher
from domain.student import Student
from domain.user import User
from services.analytics_service import AnalyticsService
import shutil
import os
from datetime import datetime


class AdminController:
    def __init__(self, user_repo, report_service, grade_repo=None, 
                 group_repo=None, subject_repo=None, announcement_repo=None):
        self.user_repo = user_repo
        self.report_service = report_service
        self.grade_repo = grade_repo
        self.group_repo = group_repo
        self.subject_repo = subject_repo
        self.announcement_repo = announcement_repo
        self.analytics = AnalyticsService()
        self.current_user = None

    @require_role(["Admin"])
    def run_admin_menu(self, user):
        self.current_user = user
        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("║ ADMINISTRATOR PANELI ║")
            print("1. Foydalanuvchilarni boshqarish")
            print("2. Guruhlarni boshqarish")
            print("3. Fanlarni boshqarish")
            print("4. O'quv rejalarini boshqarish")
            print("5. E'lonlar doskasi")
            print("6. Global statistika")
            print("7. Loglarni ko'rish")
            print("8. Ma'lumotlar bazasini zaxiralash")
            print("9. Parollarni xeshga o'tkazish")
            print("0. Asosiy menyuga qaytish")

            choice = ConsoleIO.get_input("Variantni tanlang")

            # Menyu tanlovini loglaymiz
            menu_actions = {
                "1": "Foydalanuvchilarni boshqarish menyusi ochildi",
                "2": "Guruhlarni boshqarish menyusi ochildi",
                "3": "Fanlarni boshqarish menyusi ochildi",
                "4": "O'quv rejalarini boshqarish menyusi ochildi",
                "5": "E'lonlar doskasini boshqarish menyusi ochildi",
                "6": "Global statistikani ko'rish",
                "7": "Tizim loglarini ko'rish",
                "8": "Ma'lumotlar bazasining zaxira nusxasini yaratish",
                "9": "Parollarni xeshli formatga o'tkazish"
            }
            if choice in menu_actions:
                import datetime
                with open("logs.txt", "a", encoding="utf-8") as f:
                    time_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    user_name = user.username if user and hasattr(user, 'username') else "Noma'lum"
                    f.write(f"[{time_str}] User: {user_name} | Action: {menu_actions[choice]}\n")

            if choice == "1":
                self._manage_users()
            elif choice == "2":
                self._manage_groups()
            elif choice == "3":
                self._manage_subjects()
            elif choice == "4":
                self._manage_curriculum()
            elif choice == "5":
                self._manage_notice_board()
            elif choice == "6":
                self._global_stats()
            elif choice == "7":
                self._view_logs()
            elif choice == "8":
                self._database_backup()
            elif choice == "9":
                self._migrate_passwords()
            elif choice == "0":
                break

    def _manage_users(self):
        """Foydalanuvchilarni to'liq boshqarish: ko'rish, qo'shish, o'chirish, tahrirlash, parolni qayta tiklash"""
        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("Foydalanuvchilarni boshqarish")
            print("1. Foydalanuvchilarni ko'rish")
            print("2. Foydalanuvchini ro'yxatdan o'tkazish")
            print("3. Foydalanuvchini tahrirlash")
            print("4. Foydalanuvchini o'chirish")
            print("5. Parolni qayta tiklash")
            print("0. Orqaga")

            choice = ConsoleIO.get_input("Variantni tanlang")

            if choice == "1":
                self._view_users()
            elif choice == "2":
                self._register_user()
            elif choice == "3":
                self._edit_user()
            elif choice == "4":
                self._delete_user()
            elif choice == "5":
                self._reset_password()
            elif choice == "0":
                break

    @log_action(action_description="Foydalanuvchilar ro'yxatini ko'rish")
    def _view_users(self):
        users = self.user_repo.get_all()
        if not users:
            ConsoleIO.show_warning("Tizimda foydalanuvchilar topilmadi.")
            input("\nQaytish uchun Enter tugmasini bosing...")
            return

        headers = ["ID", "Rol", "Foydalanuvchi nomi", "To'liq ism", "Guruh/Fanlar"]
        role_names = {"Admin": "Administrator", "Teacher": "O'qituvchi", "Student": "Talaba"}
        data = []
        for u in users:
            extra_info = ""
            if u.role == "Student" and u.group_id:
                group = self.group_repo.get_by_id(u.group_id) if self.group_repo else None
                extra_info = f"{group.name if group else 'Topilmadi'}"
            elif u.role == "Teacher":
                # Fanlar va guruhlar nomlarini ko'rsatamiz
                subjects_names = []
                if u.assigned_subjects and self.subject_repo:
                    for subj_id in u.assigned_subjects:
                        subj = self.subject_repo.get_by_id(subj_id)
                        if subj:
                            subjects_names.append(subj.name)
                
                groups_names = []
                if u.assigned_groups and self.group_repo:
                    for grp_id in u.assigned_groups:
                        grp = self.group_repo.get_by_id(grp_id)
                        if grp:
                            groups_names.append(grp.name)
                
                if subjects_names or groups_names:
                    parts = []
                    if groups_names:
                        parts.append(f"Guruhlar: {', '.join(groups_names)}")
                    if subjects_names:
                        parts.append(f"Fanlar: {', '.join(subjects_names)}")
                    extra_info = " | ".join(parts)
                else:
                    extra_info = "Tayinlanmagan"
            data.append([u.id, role_names.get(u.role, u.role), u.username, u.full_name, extra_info])
        ConsoleIO.draw_table(headers, data)
        input("\nQaytish uchun Enter tugmasini bosing...")

    @log_action(action_description="Yangi foydalanuvchini ro'yxatdan o'tkazish")
    def _register_user(self):
        ConsoleIO.show_header("Yangi foydalanuvchini ro'yxatdan o'tkazish")
        existing_users = self.user_repo.get_all()

        # Rolni tanlash
        print("Rolni tanlang:")
        print("1. Administrator")
        print("2. O'qituvchi")
        print("3. Talaba")
        role_choice = ConsoleIO.get_input("Rol (1-3)")

        role_map = {"1": "Admin", "2": "Teacher", "3": "Student"}
        if role_choice not in role_map:
            ConsoleIO.show_error("Noto'g'ri rol tanlovi.")
            input("Enter tugmasini bosing...")
            return

        role = role_map[role_choice]

        # Login kiritish
        while True:
            username = ConsoleIO.get_input("Foydalanuvchi nomi (min. 3 belgi)")
            if Validator.is_valid_username(username, existing_users):
                break
            ConsoleIO.show_error("Foydalanuvchi nomi juda qisqa yoki allaqachon mavjud!")

        # Parol kiritish
        password = ConsoleIO.get_input("Parol")

        # To'liq ism kiritish
        full_name = ConsoleIO.get_input("To'liq ism")

        # ID yaratish
        max_id = max([u.id for u in existing_users]) if existing_users else 0
        new_id = max_id + 1

        # Yangi maydonlar bilan foydalanuvchi yaratish
        if role == "Admin":
            new_user = Admin(new_id, username, password, full_name)
        elif role == "Teacher":
            # O'qituvchi uchun guruhlar va fanlarni keyinroq tayinlash mumkin
            new_user = Teacher(new_id, username, password, full_name, [], [])
        else:
            # Talaba uchun guruhni keyinroq tayinlash mumkin
            group_id = None
            if self.group_repo:
                groups = self.group_repo.get_all()
                if groups:
                    headers = ["ID", "Guruh nomi"]
                    data = [[g.id, g.name] for g in groups]
                    ConsoleIO.draw_table(headers, data)
                    group_input = ConsoleIO.get_input("Guruh ID kiriting (yoki o'tkazib yuborish uchun Enter bosing)")
                    if group_input and group_input.isdigit():
                        group_id = int(group_input)
            new_user = Student(new_id, username, password, full_name, group_id)

        self.user_repo.add(new_user)
        role_names = {"Admin": "Administrator", "Teacher": "O'qituvchi", "Student": "Talaba"}
        ConsoleIO.show_message(f"Foydalanuvchi '{username}' muvaffaqiyatli ro'yxatdan o'tkazildi {role_names.get(role, role)} sifatida.")
        input("Enter tugmasini bosing...")

    @log_action(action_description="Foydalanuvchini tahrirlash")
    def _edit_user(self):
        """Foydalanuvchini tahrirlash: ism, guruh (talabalar uchun), guruhlar va fanlar (o'qituvchilar uchun) o'zgartirish"""
        ConsoleIO.show_header("Foydalanuvchini tahrirlash")
        users = self.user_repo.get_all()
        
        if not users:
            ConsoleIO.show_warning("Foydalanuvchilar topilmadi.")
            input("Enter tugmasini bosing...")
            return

        headers = ["ID", "Rol", "Foydalanuvchi nomi", "To'liq ism", "Guruh/Fanlar"]
        role_names = {"Admin": "Administrator", "Teacher": "O'qituvchi", "Student": "Talaba"}
        data = []
        for u in users:
            extra_info = ""
            if u.role == "Student" and u.group_id:
                group = self.group_repo.get_by_id(u.group_id) if self.group_repo else None
                extra_info = f"{group.name if group else 'Topilmadi'}"
            elif u.role == "Teacher":
                # Fanlar va guruhlar nomlarini ko'rsatamiz
                subjects_names = []
                if u.assigned_subjects and self.subject_repo:
                    for subj_id in u.assigned_subjects:
                        subj = self.subject_repo.get_by_id(subj_id)
                        if subj:
                            subjects_names.append(subj.name)
                
                groups_names = []
                if u.assigned_groups and self.group_repo:
                    for grp_id in u.assigned_groups:
                        grp = self.group_repo.get_by_id(grp_id)
                        if grp:
                            groups_names.append(grp.name)
                
                if subjects_names or groups_names:
                    parts = []
                    if groups_names:
                        parts.append(f"Guruhlar: {', '.join(groups_names)}")
                    if subjects_names:
                        parts.append(f"Fanlar: {', '.join(subjects_names)}")
                    extra_info = " | ".join(parts)
                else:
                    extra_info = "Tayinlanmagan"
            data.append([u.id, role_names.get(u.role, u.role), u.username, u.full_name, extra_info])
        ConsoleIO.draw_table(headers, data)

        user_id = ConsoleIO.get_input("Tahrirlash uchun foydalanuvchi ID kiriting")
        user = self.user_repo.get_by_id(user_id)

        if not user:
            ConsoleIO.show_error(f"ID {user_id} ({user_id}) bo'lgan foydalanuvchi topilmadi.")
            input("Enter tugmasini bosing...")
            return

        ConsoleIO.show_header(f"Tahrirlash: {user.full_name} ({role_names.get(user.role, user.role)})")
        
        # Joriy ma'lumotlarni ko'rsatamiz
        print(f"Joriy foydalanuvchi nomi: {user.username}")
        print(f"Joriy to'liq ism: {user.full_name}")
        print(f"Joriy rol: {role_names.get(user.role, user.role)}")
        
        # Username o'zgartirish
        new_username = ConsoleIO.get_input("Yangi foydalanuvchi nomi (yoki o'zgartirmaslik uchun Enter bosing)")
        if new_username:
            # Usernamening noyobligini tekshiramiz
            existing_users = self.user_repo.get_all()
            if any(u.username == new_username and u.id != user.id for u in existing_users):
                ConsoleIO.show_error("Foydalanuvchi nomi allaqachon band!")
                input("Enter tugmasini bosing...")
                return
            if len(new_username) < 3:
                ConsoleIO.show_error("Foydalanuvchi nomi kamida 3 ta belgidan iborat bo'lishi kerak!")
                input("Enter tugmasini bosing...")
                return
            user.username = new_username
        
        # To'liq ismni o'zgartirish
        new_full_name = ConsoleIO.get_input("Yangi to'liq ism (yoki o'zgartirmaslik uchun Enter bosing)")
        if new_full_name:
            user.full_name = new_full_name

        # Rolni o'zgartirish
        print("\nRolni o'zgartirish?")
        print("1. Administrator")
        print("2. O'qituvchi")
        print("3. Talaba")
        print("0. O'zgartirmaslik")
        role_choice = ConsoleIO.get_input("Variantni tanlang (0-3)")
        
        role_changed = False
        if role_choice in ["1", "2", "3"]:
            role_map = {"1": "Admin", "2": "Teacher", "3": "Student"}
            new_role = role_map[role_choice]
            
            if new_role != user.role:
                role_changed = True
                old_role = user.role
                
                # Joriy ma'lumotlarni saqlaymiz
                password_hash = user.get_password_hash()
                username = user.username
                full_name = user.full_name
                needs_change = user.needs_password_change
                
                # Rol o'zgarganda to'g'ri turdagi yangi obyekt yaratamiz
                # Ma'lumotlarni O'CHIRMAYMIZ (baholar, davomat) - ular user.id ga bog'langan va saqlanadi
                if new_role == "Admin":
                    from domain.admin import Admin
                    user = Admin(user.id, username, password_hash, full_name, needs_change)
                elif new_role == "Teacher":
                    from domain.teacher import Teacher
                    # Mavjud guruhlar va fanlarni saqlaymiz, agar mavjud bo'lsa
                    assigned_groups = getattr(user, 'assigned_groups', []) or []
                    assigned_subjects = getattr(user, 'assigned_subjects', []) or []
                    user = Teacher(user.id, username, password_hash, full_name, assigned_subjects, assigned_groups, needs_change)
                elif new_role == "Student":
                    from domain.student import Student
                    # group_id ni saqlaymiz, agar mavjud bo'lsa
                    group_id = getattr(user, 'group_id', None)
                    user = Student(user.id, username, password_hash, full_name, group_id, needs_change)
                
                ConsoleIO.show_status(f"Rol {role_names.get(old_role, old_role)}dan {role_names.get(new_role, new_role)}ga o'zgartirildi. Foydalanuvchi ma'lumotlari (baholar, davomat) saqlanib, rol qaytarilganda mavjud bo'ladi.", "info")

        # Talabalar uchun: guruhni o'zgartirish
        if user.role == "Student":
            if self.group_repo:
                # Joriy guruhni ko'rsatamiz
                if user.group_id:
                    current_group = self.group_repo.get_by_id(user.group_id)
                    if current_group:
                        print(f"\nJoriy guruh:")
                        headers = ["ID", "Nomi"]
                        data = [[current_group.id, current_group.name]]
                        ConsoleIO.draw_table(headers, data)
                    else:
                        print(f"\nJoriy guruh: Tayinlanmagan (ID {user.group_id} topilmadi)")
                else:
                    print(f"\nJoriy guruh: Tayinlanmagan")
                
                # Foydalanuvchi guruhni o'zgartirmoqchi yoki yo'qligini so'raymiz
                change_group = ConsoleIO.get_input("Guruhni o'zgartirish? (y/n)")
                if change_group.lower() == "y":
                    groups = self.group_repo.get_all()
                    if groups:
                        print("\nMavjud guruhlar:")
                        headers = ["ID", "Nomi"]
                        data = [[g.id, g.name] for g in groups]
                        ConsoleIO.draw_table(headers, data)
                        group_input = ConsoleIO.get_input("Yangi guruh ID kiriting (yoki guruhni olib tashlash uchun Enter bosing)")
                        if group_input:
                            if group_input.isdigit():
                                new_group_id = int(group_input)
                                if self.group_repo.get_by_id(new_group_id):
                                    user.group_id = new_group_id
                                    group = self.group_repo.get_by_id(new_group_id)
                                    ConsoleIO.show_message(f"Guruh '{group.name}' ga o'zgartirildi (ID: {new_group_id}: {group.name}).")
                                else:
                                    group = self.group_repo.get_by_id(new_group_id) if self.group_repo else None
                                    ConsoleIO.show_error(f"ID {new_group_id} ({group.name if group else 'topilmadi'}) bo'lgan guruh topilmadi.")
                                    input("Enter tugmasini bosing...")
                                    return
                            else:
                                ConsoleIO.show_error("Noto'g'ri guruh ID.")
                                input("Enter tugmasini bosing...")
                                return
                        else:
                            # Guruhni olib tashlaymiz
                            user.group_id = None
                            ConsoleIO.show_message("Guruh olib tashlandi.")
                    else:
                        ConsoleIO.show_warning("Mavjud guruhlar yo'q.")

        # O'qituvchilar uchun: guruhlar va fanlarni boshqarish
        elif user.role == "Teacher":
            if self.group_repo and self.subject_repo:
                # Guruhlarni boshqarish
                # Joriy guruhlarni nomlari bilan ko'rsatamiz
                if user.assigned_groups:
                    print("\nJoriy guruhlar:")
                    current_groups_data = []
                    for group_id in user.assigned_groups:
                        group = self.group_repo.get_by_id(group_id)
                        if group:
                            current_groups_data.append([group.id, group.name])
                    if current_groups_data:
                        headers = ["ID", "Nomi"]
                        ConsoleIO.draw_table(headers, current_groups_data)
                else:
                    print("\nJoriy guruhlar: Yo'q")
                
                groups = self.group_repo.get_all()
                if groups:
                    print("\n1. Guruh qo'shish")
                    print("2. Guruhni o'chirish")
                    group_choice = ConsoleIO.get_input("Variantni tanlang (yoki o'tkazib yuborish uchun Enter bosing)")
                    
                    if group_choice == "1":
                        # Faqat hali qo'shilmagan guruhlarni ko'rsatamiz
                        available_groups = [g for g in groups if g.id not in (user.assigned_groups or [])]
                        if available_groups:
                            print("\nQo'shish uchun mavjud guruhlar:")
                            headers = ["ID", "Nomi"]
                            data = [[g.id, g.name] for g in available_groups]
                            ConsoleIO.draw_table(headers, data)
                            group_id_input = ConsoleIO.get_input("Qo'shish uchun guruh ID kiriting")
                            if group_id_input and group_id_input.isdigit():
                                group_id = int(group_id_input)
                                if self.group_repo.get_by_id(group_id):
                                    if group_id not in (user.assigned_groups or []):
                                        if user.assigned_groups is None:
                                            user.assigned_groups = []
                                        user.assigned_groups.append(group_id)
                                        group = self.group_repo.get_by_id(group_id)
                                        ConsoleIO.show_message(f"Guruh '{group.name}' (ID: {group_id}: {group.name}) qo'shildi.")
                                    else:
                                        ConsoleIO.show_warning("Guruh allaqachon biriktirilgan.")
                                else:
                                    ConsoleIO.show_error("Guruh topilmadi.")
                        else:
                            ConsoleIO.show_warning("Qo'shish uchun mavjud guruhlar yo'q.")
                    elif group_choice == "2":
                        # Faqat allaqachon qo'shilgan guruhlarni ko'rsatamiz
                        if user.assigned_groups:
                            print("\nO'chirish uchun guruhlar:")
                            groups_to_remove = []
                            for group_id in user.assigned_groups:
                                group = self.group_repo.get_by_id(group_id)
                                if group:
                                    groups_to_remove.append([group.id, group.name])
                            if groups_to_remove:
                                headers = ["ID", "Nomi"]
                                ConsoleIO.draw_table(headers, groups_to_remove)
                                group_id_input = ConsoleIO.get_input("O'chirish uchun guruh ID kiriting")
                                if group_id_input and group_id_input.isdigit():
                                    group_id = int(group_id_input)
                                    if group_id in user.assigned_groups:
                                        group = self.group_repo.get_by_id(group_id)
                                        user.assigned_groups.remove(group_id)
                                        ConsoleIO.show_message(f"Guruh '{group.name}' (ID: {group_id}: {group.name}) o'chirildi.")
                                    else:
                                        ConsoleIO.show_error("Guruh bu o'qituvchiga biriktirilmagan.")
                        else:
                            ConsoleIO.show_warning("O'chirish uchun guruhlar yo'q.")

                # Fanlarni boshqarish
                # Joriy fanlarni nomlari bilan ko'rsatamiz
                if user.assigned_subjects:
                    print("\nJoriy fanlar:")
                    current_subjects_data = []
                    for subject_id in user.assigned_subjects:
                        subject = self.subject_repo.get_by_id(subject_id)
                        if subject:
                            current_subjects_data.append([subject.id, subject.name])
                    if current_subjects_data:
                        headers = ["ID", "Nomi"]
                        ConsoleIO.draw_table(headers, current_subjects_data)
                else:
                    print("\nJoriy fanlar: Yo'q")
                
                subjects = self.subject_repo.get_all()
                if subjects:
                    print("\n1. Fan qo'shish")
                    print("2. Fanni o'chirish")
                    subject_choice = ConsoleIO.get_input("Variantni tanlang (yoki o'tkazib yuborish uchun Enter bosing)")
                    
                    if subject_choice == "1":
                        # Faqat hali qo'shilmagan fanlarni ko'rsatamiz
                        available_subjects = [s for s in subjects if s.id not in (user.assigned_subjects or [])]
                        if available_subjects:
                            print("\nQo'shish uchun mavjud fanlar:")
                            headers = ["ID", "Nomi"]
                            data = [[s.id, s.name] for s in available_subjects]
                            ConsoleIO.draw_table(headers, data)
                            subject_id_input = ConsoleIO.get_input("Qo'shish uchun fan ID kiriting")
                            if subject_id_input and subject_id_input.isdigit():
                                subject_id = int(subject_id_input)
                                if self.subject_repo.get_by_id(subject_id):
                                    if subject_id not in (user.assigned_subjects or []):
                                        if user.assigned_subjects is None:
                                            user.assigned_subjects = []
                                        user.assigned_subjects.append(subject_id)
                                        subject = self.subject_repo.get_by_id(subject_id)
                                        ConsoleIO.show_message(f"Fan '{subject.name}' (ID: {subject_id}: {subject.name}) qo'shildi.")
                                    else:
                                        ConsoleIO.show_warning("Fan allaqachon biriktirilgan.")
                                else:
                                    ConsoleIO.show_error("Fan topilmadi.")
                        else:
                            ConsoleIO.show_warning("Qo'shish uchun mavjud fanlar yo'q.")
                    elif subject_choice == "2":
                        # Faqat allaqachon qo'shilgan fanlarni ko'rsatamiz
                        if user.assigned_subjects:
                            print("\nO'chirish uchun fanlar:")
                            subjects_to_remove = []
                            for subject_id in user.assigned_subjects:
                                subject = self.subject_repo.get_by_id(subject_id)
                                if subject:
                                    subjects_to_remove.append([subject.id, subject.name])
                            if subjects_to_remove:
                                headers = ["ID", "Nomi"]
                                ConsoleIO.draw_table(headers, subjects_to_remove)
                                subject_id_input = ConsoleIO.get_input("O'chirish uchun fan ID kiriting")
                                if subject_id_input and subject_id_input.isdigit():
                                    subject_id = int(subject_id_input)
                                    if subject_id in user.assigned_subjects:
                                        subject = self.subject_repo.get_by_id(subject_id)
                                        user.assigned_subjects.remove(subject_id)
                                        ConsoleIO.show_message(f"Fan '{subject.name}' (ID: {subject_id}: {subject.name}) o'chirildi.")
                                    else:
                                        ConsoleIO.show_error("Fan bu o'qituvchiga biriktirilmagan.")
                        else:
                            ConsoleIO.show_warning("O'chirish uchun fanlar yo'q.")

        # O'zgarishlarni saqlaymiz
        # Agar rol o'zgarganda, obyekt to'g'ri turda ekanligiga ishonch hosil qilamiz
        self.user_repo.update(user)
        ConsoleIO.show_message(f"Foydalanuvchi '{user.username}' muvaffaqiyatli yangilandi.")
        if role_changed:
            ConsoleIO.show_status("Eslatma: Foydalanuvchining baholari va davomati saqlanib, tegishli rol qaytarilganda mavjud bo'ladi.", "info")
        input("Enter tugmasini bosing...")

    @log_action(action_description="Foydalanuvchini o'chirish")
    def _delete_user(self):
        ConsoleIO.show_header("Foydalanuvchini o'chirish")
        users = self.user_repo.get_all()
        
        if not users:
            ConsoleIO.show_warning("O'chirish uchun foydalanuvchilar yo'q.")
            input("Enter tugmasini bosing...")
            return

        headers = ["ID", "Rol", "Foydalanuvchi nomi", "To'liq ism"]
        role_names = {"Admin": "Administrator", "Teacher": "O'qituvchi", "Student": "Talaba"}
        data = [[u.id, role_names.get(u.role, u.role), u.username, u.full_name] for u in users]
        ConsoleIO.draw_table(headers, data)

        user_id = ConsoleIO.get_input("O'chirish uchun foydalanuvchi ID kiriting")
        user = self.user_repo.get_by_id(user_id)

        if not user:
            ConsoleIO.show_error(f"ID {user_id} bo'lgan foydalanuvchi topilmadi.")
            input("Enter tugmasini bosing...")
            return

        # Tasdiqlash
        confirm = ConsoleIO.get_input(f"Foydalanuvchini '{user.username}' o'chirish? (y/n)").lower()
        if confirm == "y":
            self.user_repo.delete(user_id)
            ConsoleIO.show_message(f"Foydalanuvchi '{user.username}' muvaffaqiyatli o'chirildi.")
        else:
            ConsoleIO.show_status("O'chirish bekor qilindi.", "info")
        input("Enter tugmasini bosing...")

    @log_action(action_description="Foydalanuvchi parolini qayta tiklash")
    def _reset_password(self):
        ConsoleIO.show_header("Parolni qayta tiklash")
        users = self.user_repo.get_all()
        
        if not users:
            ConsoleIO.show_warning("Foydalanuvchilar topilmadi.")
            input("Enter tugmasini bosing...")
            return

        headers = ["ID", "Rol", "Foydalanuvchi nomi", "To'liq ism"]
        role_names = {"Admin": "Administrator", "Teacher": "O'qituvchi", "Student": "Talaba"}
        data = [[u.id, role_names.get(u.role, u.role), u.username, u.full_name] for u in users]
        ConsoleIO.draw_table(headers, data)

        user_id = ConsoleIO.get_input("Foydalanuvchi ID kiriting")
        user = self.user_repo.get_by_id(user_id)

        if not user:
            ConsoleIO.show_error(f"ID {user_id} bo'lgan foydalanuvchi topilmadi.")
            input("Enter tugmasini bosing...")
            return

        new_password = ConsoleIO.get_input("Yangi parol kiriting")
        # Parolni qayta tiklashda needs_password_change flagini o'rnatamiz
        self.user_repo.update_password(user_id, new_password, needs_change=True)
        ConsoleIO.show_message(f"Foydalanuvchi '{user.username}' uchun parol qayta tiklandi. Foydalanuvchi keyingi kirishda parolni o'zgartirishi kerak.")
        input("Enter tugmasini bosing...")

    @log_action(action_description="Global statistikani ko'rish")
    def _global_stats(self):
        ConsoleIO.show_header("Global statistika paneli")
        
        if not self.grade_repo:
            ConsoleIO.show_warning("Baholar repozitoriyasi mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        stats = self.analytics.get_system_summary(self.user_repo, self.grade_repo)
        
        print(f"\n{'Metrika':<30} | {'Qiymat':<15}")
        print("-" * 50)
        print(f"{'Jami foydalanuvchilar':<30} | {stats['total_users']:<15}")
        print(f"{'Talabalar soni':<30} | {stats['students_count']:<15}")
        ortacha_baho = "O'rtacha baho (maktab)"
        print(f"{ortacha_baho:<30} | {stats['avg_score']:<15}")
        
        input("\nQaytish uchun Enter tugmasini bosing...")

    @log_action(action_description="Tizim loglarini ko'rish")
    def _view_logs(self):
        ConsoleIO.show_header("Tizim loglari (Audit)")
        
        filter_username = ConsoleIO.get_input("Foydalanuvchi nomi bo'yicha filtrlash (yoki barchasi uchun Enter bosing)")
        filter_username = filter_username.strip() if filter_username else None

        try:
            with open("logs.txt", "r", encoding="utf-8") as f:
                logs = f.readlines()
                
            if not logs:
                ConsoleIO.show_warning("Loglar bo'sh.")
                input("\nQaytish uchun Enter tugmasini bosing...")
                return

            # Username bo'yicha filtrlash
            if filter_username:
                logs = [line for line in logs if f"User: {filter_username}" in line]
                if not logs:
                    ConsoleIO.show_warning(f"Foydalanuvchi '{filter_username}' uchun loglar topilmadi.")
                    input("\nQaytish uchun Enter tugmasini bosing...")
                    return

            # Oxirgi 50 yozuvni ko'rsatamiz
            display_logs = logs[-50:] if len(logs) > 50 else logs
            
            print(f"\n{'Vaqt':<20} | {'Foydalanuvchi':<20} | {'Harakat'}")
            print("-" * 80)
            for line in display_logs:
                line = line.strip()
                if line:
                    # Log qatorini tahlil qilamiz [timestamp] User: username | Action: action
                    # Format: [2026-01-26 02:31:57] User: admin | Action: Foydalanuvchilar ro'yxatini ko'rish
                    if " | " in line:
                        # Qator boshidan vaqtni ajratamiz
                        time_part = ""
                        if line.startswith("[") and "]" in line:
                            time_end = line.index("]")
                            time_part = line[1:time_end].strip()
                            # Keyingi tahlil uchun vaqtni qatordan olib tashlaymiz
                            line = line[time_end + 1:].strip()
                        
                        # Endi qolgan qismni tahlil qilamiz
                        parts = line.split(" | ")
                        
                        # Foydalanuvchini ajratamiz
                        user_part = "Noma'lum"
                        for part in parts:
                            if "User: " in part:
                                user_part = part.replace("User: ", "").strip()
                                break
                        
                        # Harakatni ajratamiz
                        action_part = "Noma'lum"
                        for part in parts:
                            if "Action: " in part:
                                action_part = part.replace("Action: ", "").strip()
                                break
                        
                        # Faqat ajratilgan komponentlarni chiqaramiz
                        print(f"{time_part:<20} | {user_part:<20} | {action_part}")
                else:
                        print(line)
        except FileNotFoundError:
            ConsoleIO.show_error("logs.txt fayli topilmadi.")
        
        input("\nQaytish uchun Enter tugmasini bosing...")

    @log_action(action_description="Ma'lumotlar bazasining zaxira nusxasini yaratish")
    def _database_backup(self):
        ConsoleIO.show_header("Ma'lumotlar bazasini zaxiralash")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = f"backups/{timestamp}"
        os.makedirs(backup_dir, exist_ok=True)

        # data/ dan barcha JSON fayllarni ko'chiramiz
        data_files = ["users.json", "grades.json", "attendance.json", 
                     "groups.json", "subjects.json", "announcements.json"]
        copied_files = []

        for filename in data_files:
            src = f"data/{filename}"
            if os.path.exists(src):
                dst = f"{backup_dir}/{filename}"
                shutil.copy2(src, dst)
                copied_files.append(filename)

        if copied_files:
            ConsoleIO.show_message(f"Zaxira nusxasi muvaffaqiyatli yaratildi: {backup_dir}")
            ConsoleIO.show_status(f"Fayllar ko'chirildi: {', '.join(copied_files)}", "info")
        else:
            ConsoleIO.show_warning("Zaxiralash uchun ma'lumotlar fayllari topilmadi.")
        
        input("Enter tugmasini bosing...")

    def _manage_groups(self):
        """Guruhlar uchun CRUD"""
        if not self.group_repo:
            ConsoleIO.show_error("Guruhlar repozitoriyasi mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("Guruhlarni boshqarish")
            print("1. Guruhlar ro'yxati")
            print("2. Guruh yaratish")
            print("3. Guruhni o'chirish")
            print("0. Orqaga")

            choice = ConsoleIO.get_input("Variantni tanlang")
            
            if choice == "1":
                groups = self.group_repo.get_all()
                if groups:
                    headers = ["ID", "Nomi", "Rejadagi fanlar"]
                    data = []
                    for g in groups:
                        subject_count = len(g.curriculum_subject_ids)
                        data.append([g.id, g.name, f"{subject_count} fanlar"])
                    ConsoleIO.draw_table(headers, data)
                else:
                    ConsoleIO.show_warning("Guruhlar topilmadi.")
                input("\nEnter tugmasini bosing...")
            
            elif choice == "2":
                name = ConsoleIO.get_input("Guruh nomi")
                if name:
                    groups = self.group_repo.get_all()
                    max_id = max([g.id for g in groups]) if groups else 0
                    from domain.group import Group
                    new_group = Group(group_id=max_id + 1, name=name, curriculum_subject_ids=[])
                    self.group_repo.add(new_group)
                    ConsoleIO.show_message(f"Guruh '{name}' muvaffaqiyatli yaratildi.")
                input("Enter tugmasini bosing...")
            
            elif choice == "3":
                groups = self.group_repo.get_all()
                if groups:
                    headers = ["ID", "Nomi"]
                    data = [[g.id, g.name] for g in groups]
                    ConsoleIO.draw_table(headers, data)
                    group_id = ConsoleIO.get_input("O'chirish uchun guruh ID kiriting")
                    
                    # Validatsiya: guruh mavjudligini tekshirish
                    if group_id and group_id.isdigit():
                        group_to_delete = self.group_repo.get_by_id(group_id)
                        if not group_to_delete:
                            ConsoleIO.show_error(f"ID {group_id} bo'lgan guruh mavjud emas!")
                            input("Enter tugmasini bosing...")
                            continue
                        
                        if ConsoleIO.confirm_action(f"Guruhni '{group_to_delete.name}' (ID: {group_id}: {group_to_delete.name}) o'chirish?"):
                            self.group_repo.delete(group_id)
                            ConsoleIO.show_message("Guruh o'chirildi.")
                    else:
                        ConsoleIO.show_error("Noto'g'ri guruh ID. Iltimos, raqam kiriting.")
                else:
                    ConsoleIO.show_warning("O'chirish uchun guruhlar yo'q.")
                input("Enter tugmasini bosing...")
            
            elif choice == "0":
                break

    def _manage_subjects(self):
        """Fanlar uchun CRUD"""
        if not self.subject_repo:
            ConsoleIO.show_error("Fanlar repozitoriyasi mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("Fanlarni boshqarish")
            print("1. Fanlar ro'yxati")
            print("2. Fan yaratish")
            print("3. Fanni o'chirish")
            print("0. Orqaga")

            choice = ConsoleIO.get_input("Variantni tanlang")
            
            if choice == "1":
                subjects = self.subject_repo.get_all()
                if subjects:
                    headers = ["ID", "Nomi"]
                    data = [[s.id, s.name] for s in subjects]
                    ConsoleIO.draw_table(headers, data)
                else:
                    ConsoleIO.show_warning("Fanlar topilmadi.")
                input("\nEnter tugmasini bosing...")
            
            elif choice == "2":
                name = ConsoleIO.get_input("Fan nomi")
                if name:
                    subjects = self.subject_repo.get_all()
                    max_id = max([s.id for s in subjects]) if subjects else 0
                    from domain.subject import Subject
                    new_subject = Subject(subject_id=max_id + 1, name=name)
                    self.subject_repo.add(new_subject)
                    ConsoleIO.show_message(f"Fan '{name}' muvaffaqiyatli yaratildi.")
                input("Enter tugmasini bosing...")
            
            elif choice == "3":
                subjects = self.subject_repo.get_all()
                if subjects:
                    headers = ["ID", "Nomi"]
                    data = [[s.id, s.name] for s in subjects]
                    ConsoleIO.draw_table(headers, data)
                    subject_id = ConsoleIO.get_input("O'chirish uchun fan ID kiriting")
                    
                    # Validatsiya: fan mavjudligini tekshirish
                    if subject_id and subject_id.isdigit():
                        subject_to_delete = self.subject_repo.get_by_id(subject_id)
                        if not subject_to_delete:
                            ConsoleIO.show_error(f"ID {subject_id} bo'lgan fan mavjud emas!")
                            subjects_list = ", ".join([f"{s.id}: {s.name}" for s in subjects])
                            ConsoleIO.show_status(f"Mavjud fanlar: {subjects_list}", "info")
                            input("Enter tugmasini bosing...")
                            continue
                        
                        if ConsoleIO.confirm_action(f"Fanni '{subject_to_delete.name}' (ID: {subject_id}: {subject_to_delete.name}) o'chirish?"):
                            self.subject_repo.delete(subject_id)
                            ConsoleIO.show_message("Fan o'chirildi.")
                    else:
                        ConsoleIO.show_error("Noto'g'ri fan ID. Iltimos, raqam kiriting.")
                else:
                    ConsoleIO.show_warning("O'chirish uchun fanlar yo'q.")
                input("Enter tugmasini bosing...")
            
            elif choice == "0":
                break

    def _manage_curriculum(self):
        """O'quv rejalarini boshqarish (fanlarni guruhlarga tayinlash)"""
        if not self.group_repo or not self.subject_repo:
            ConsoleIO.show_error("Repozitoriyalar mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        # Guruhni tanlash
        groups = self.group_repo.get_all()
        if not groups:
            ConsoleIO.show_warning("Guruhlar topilmadi. Avval guruhlar yarating.")
            input("Enter tugmasini bosing...")
            return

        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("O'quv rejalarini boshqarish")
            
            headers = ["ID", "Nomi"]
            data = [[g.id, g.name] for g in groups]
            ConsoleIO.draw_table(headers, data)
            
            group_id = ConsoleIO.get_input("Guruh ID tanlang (yoki qaytish uchun '0')")
            
            if group_id == "0":
                break
            
            # Validatsiya: guruh mavjudligini tekshirish
            if not group_id or not group_id.isdigit():
                ConsoleIO.show_error("Noto'g'ri guruh ID. Iltimos, raqam kiriting.")
                input("Enter tugmasini bosing...")
                continue
            
            group = self.group_repo.get_by_id(group_id)
            
            if not group:
                ConsoleIO.show_error(f"ID {group_id} bo'lgan guruh mavjud emas!")
                groups_list = ", ".join([f"{g.id}: {g.name}" for g in groups])
                ConsoleIO.show_status(f"Mavjud guruhlar: {groups_list}", "info")
                input("Enter tugmasini bosing...")
                continue

            # Tanlangan guruh uchun o'quv rejasini boshqarish
            while True:
                ConsoleIO.clear_screen()
                ConsoleIO.show_header(f"Guruh uchun o'quv rejasi: {group.name}")
                
                # Rejadagi joriy fanlarni ko'rsatamiz
                current_subjects = []
                all_subjects = self.subject_repo.get_all()
                for subj_id in group.curriculum_subject_ids:
                    subj = self.subject_repo.get_by_id(subj_id)
                    if subj:
                        current_subjects.append(subj)
                
                if current_subjects:
                    print("\nO'quv rejasidagi joriy fanlar:")
                    headers = ["ID", "Nomi"]
                    data = [[s.id, s.name] for s in current_subjects]
                    ConsoleIO.draw_table(headers, data)
                else:
                    ConsoleIO.show_warning("O'quv rejasida hali fanlar yo'q.")
                
                print("\n1. O'quv rejasiga fan qo'shish")
                print("2. O'quv rejasidan fanni olib tashlash")
                print("0. Orqaga")
                
                choice = ConsoleIO.get_input("Variantni tanlang")
                
                if choice == "1":
                    # Barcha mavjud fanlarni ko'rsatamiz (rejada hali yo'q)
                    available_subjects = [s for s in all_subjects if s.id not in group.curriculum_subject_ids]
                    if available_subjects:
                        ConsoleIO.clear_screen()
                        ConsoleIO.show_header("O'quv rejasiga fan qo'shish")
                        print("\nQo'shish uchun mavjud fanlar:")
                        headers = ["ID", "Nomi"]
                        data = [[s.id, s.name] for s in available_subjects]
                        ConsoleIO.draw_table(headers, data)
                        subject_id = ConsoleIO.get_input("Qo'shish uchun fan ID kiriting")
                        
                        # Validatsiya: fan mavjudligini tekshirish
                        if subject_id and subject_id.isdigit():
                            subject_id_int = int(subject_id)
                            subject_to_add = self.subject_repo.get_by_id(subject_id_int)
                            
                            if not subject_to_add:
                                ConsoleIO.show_error(f"ID {subject_id} bo'lgan fan mavjud emas!")
                                subjects_list = ", ".join([f"{s.id}: {s.name}" for s in available_subjects])
                                ConsoleIO.show_status(f"Mavjud fanlar: {subjects_list}", "info")
                                input("Enter tugmasini bosing...")
                                continue
                            
                            if subject_id_int not in group.curriculum_subject_ids:
                                group.curriculum_subject_ids.append(subject_id_int)
                                self.group_repo.update(group)
                                ConsoleIO.show_message(f"Fan '{subject_to_add.name}' o'quv rejasiga qo'shildi.")
                            else:
                                ConsoleIO.show_error("Fan allaqachon o'quv rejasida.")
                        else:
                            ConsoleIO.show_error("Noto'g'ri fan ID. Iltimos, raqam kiriting.")
                    else:
                        ConsoleIO.show_warning("Qo'shish uchun mavjud fanlar yo'q.")
                    input("Enter tugmasini bosing...")
                
                elif choice == "2":
                    if current_subjects:
                        headers = ["ID", "Nomi"]
                        data = [[s.id, s.name] for s in current_subjects]
                        ConsoleIO.draw_table(headers, data)
                        subject_id = ConsoleIO.get_input("O'chirish uchun fan ID kiriting")
                        
                        # Validatsiya: fanning rejada mavjudligini tekshirish
                        if subject_id and subject_id.isdigit():
                            subject_id_int = int(subject_id)
                            subject_to_remove = self.subject_repo.get_by_id(subject_id_int)
                            
                            if not subject_to_remove:
                                ConsoleIO.show_error(f"ID {subject_id} bo'lgan fan mavjud emas!")
                                subjects_list = ", ".join([f"{s.id}: {s.name}" for s in current_subjects])
                                ConsoleIO.show_status(f"O'quv rejasidagi mavjud fanlar: {subjects_list}", "info")
                                input("Enter tugmasini bosing...")
                                continue
                            
                            if subject_id_int in group.curriculum_subject_ids:
                                group.curriculum_subject_ids.remove(subject_id_int)
                                self.group_repo.update(group)
                                ConsoleIO.show_message(f"Fan '{subject_to_remove.name}' o'quv rejasidan olib tashlandi.")
                            else:
                                ConsoleIO.show_error(f"ID {subject_id} bo'lgan fan bu guruhning o'quv rejasiga kirmaydi.")
                                current_subjects_names = []
                                for subj_id in group.curriculum_subject_ids:
                                    subj = self.subject_repo.get_by_id(subj_id)
                                    if subj:
                                        current_subjects_names.append(f"{subj.id}: {subj.name}")
                                subjects_list = ", ".join(current_subjects_names) if current_subjects_names else "yo'q"
                                ConsoleIO.show_status(f"O'quv rejasidagi joriy fanlar: {subjects_list}", "info")
                        else:
                            ConsoleIO.show_error("Noto'g'ri fan ID. Iltimos, raqam kiriting.")
                    else:
                        ConsoleIO.show_warning("O'chirish uchun fanlar yo'q.")
                    input("Enter tugmasini bosing...")
                
                elif choice == "0":
                    break

    def _manage_notice_board(self):
        """E'lonlar doskasini boshqarish"""
        if not self.announcement_repo:
            ConsoleIO.show_error("E'lonlar repozitoriyasi mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("E'lonlar doskasini boshqarish")
            print("1. E'lonlarni ko'rish")
            print("2. E'lon yaratish")
            print("3. E'lonni o'chirish")
            print("0. Orqaga")

            choice = ConsoleIO.get_input("Variantni tanlang")
            
            if choice == "1":
                announcements = self.announcement_repo.get_all()
                if announcements:
                    headers = ["ID", "Xabar", "Muallif", "Sana"]
                    data = [[a.id, a.message[:50] + "..." if len(a.message) > 50 else a.message, 
                            a.author, a.date] for a in announcements]
                    ConsoleIO.draw_table(headers, data)
                else:
                    ConsoleIO.show_warning("E'lonlar topilmadi.")
                input("\nEnter tugmasini bosing...")
            
            elif choice == "2":
                message = ConsoleIO.get_input("E'lon matni")
                if message:
                    # Xabarni muammali belgilardan tozalaymiz
                    try:
                        # Xabarni UTF-8 ga kodlash mumkinligini tekshiramiz
                        message.encode('utf-8')
                    except UnicodeEncodeError:
                        # Agar muammo bo'lsa, muammali belgilarni almashtiramiz
                        message = message.encode('utf-8', errors='replace').decode('utf-8')
                    
                    announcements = self.announcement_repo.get_all()
                    max_id = max([a.id for a in announcements]) if announcements else 0
                    from domain.announcement import Announcement
                    new_announcement = Announcement(announcement_id=max_id + 1, message=message, author=self.current_user.full_name)
                    self.announcement_repo.add(new_announcement)
                    ConsoleIO.show_message("E'lon muvaffaqiyatli yaratildi.")
                input("Enter tugmasini bosing...")
            
            elif choice == "3":
                announcements = self.announcement_repo.get_all()
                if announcements:
                    headers = ["ID", "Xabar", "Muallif"]
                    data = [[a.id, a.message[:40] + "...", a.author] for a in announcements]
                    ConsoleIO.draw_table(headers, data)
                    ann_id = ConsoleIO.get_input("O'chirish uchun e'lon ID kiriting")
                    if ConsoleIO.confirm_action(f"ID {ann_id} bo'lgan e'lonni o'chirish?"):
                        self.announcement_repo.delete(ann_id)
                        ConsoleIO.show_message("E'lon o'chirildi.")
                else:
                    ConsoleIO.show_warning("O'chirish uchun e'lonlar yo'q.")
                input("Enter tugmasini bosing...")
            
            elif choice == "0":
                break

    @log_action(action_description="Parollarni xeshli formatga o'tkazish")
    def _migrate_passwords(self):
        """Barcha parollarni xeshli formatga o'tkazish (barcha foydalanuvchilar uchun bitta operatsiya)"""
        ConsoleIO.show_header("Parollarni xeshli formatga o'tkazish")
        
        users = self.user_repo.get_all()
        if not users:
            ConsoleIO.show_warning("Foydalanuvchilar topilmadi.")
            input("Enter tugmasini bosing...")
            return

        # Qancha parolni migratsiya qilish kerakligini hisoblaymiz
        unhashed_count = sum(1 for u in users if not u.is_password_hashed())
        
        if unhashed_count == 0:
            ConsoleIO.show_message("Barcha parollar allaqachon xeshlangan!")
            input("Enter tugmasini bosing...")
            return

        ConsoleIO.show_status(f"Xeshlanmagan parolli {unhashed_count} ta foydalanuvchi topildi.", "info")
        ConsoleIO.show_status(f"Jami foydalanuvchilar: {len(users)}", "info")
        
        if not ConsoleIO.confirm_action(f"{unhashed_count} ta parolni xeshli formatga o'tkazish?"):
            ConsoleIO.show_status("Migratsiya bekor qilindi.", "info")
            input("Enter tugmasini bosing...")
            return

        # Parollarni migratsiya qilamiz
        migrated = 0
        raw_data = self.user_repo._load_raw_data()
        for user in users:
            if not user.is_password_hashed():
                # Joriy parolni olamiz (xeshlanmagan)
                current_password = user.get_password_hash()
                # Uni xeshlaymiz
                hashed_password = User.hash_password(current_password)
                # Ma'lumotlarda yangilaymiz
                for item in raw_data:
                    if str(item['id']) == str(user.id):
                        item['password_hash'] = hashed_password
                        # Eski password maydonini o'chiramiz, agar mavjud bo'lsa
                        if 'password' in item:
                            del item['password']
                        break
                migrated += 1

        # Barcha o'zgarishlarni saqlaymiz
        with open(self.user_repo.file_path, "w", encoding="utf-8") as f:
            import json
            json.dump(raw_data, f, indent=4, ensure_ascii=False)

        ConsoleIO.show_message(f"{migrated} ta parol muvaffaqiyatli xeshli formatga o'tkazildi!")
        ConsoleIO.show_status("Barcha parollar endi xavfsiz xeshlangan.", "ok")
        input("Enter tugmasini bosing...")