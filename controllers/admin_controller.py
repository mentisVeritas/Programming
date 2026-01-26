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
            ConsoleIO.show_header("║ ПАНЕЛЬ АДМИНИСТРАТОРА ║")
            print("1. Управление пользователями")
            print("2. Управление группами")
            print("3. Управление предметами")
            print("4. Управление учебными планами")
            print("5. Доска объявлений")
            print("6. Глобальная статистика")
            print("7. Просмотр логов")
            print("8. Резервное копирование БД")
            print("9. Миграция паролей в хеши")
            print("0. Вернуться в главное меню")

            choice = ConsoleIO.get_input("Выберите опцию")

            # Логируем выбор пункта меню
            menu_actions = {
                "1": "Открыто меню управления пользователями",
                "2": "Открыто меню управления группами",
                "3": "Открыто меню управления предметами",
                "4": "Открыто меню управления учебными планами",
                "5": "Открыто меню управления доской объявлений",
                "6": "Просмотр глобальной статистики",
                "7": "Просмотр системных логов",
                "8": "Создание резервной копии базы данных",
                "9": "Миграция паролей в хешированный формат"
            }
            if choice in menu_actions:
                import datetime
                with open("logs.txt", "a", encoding="utf-8") as f:
                    time_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    user_name = user.username if user and hasattr(user, 'username') else "Неизвестно"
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
        """Полное управление пользователями: просмотр, добавление, удаление, редактирование, сброс пароля"""
        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("Управление пользователями")
            print("1. Просмотр пользователей")
            print("2. Зарегистрировать пользователя")
            print("3. Редактировать пользователя")
            print("4. Удалить пользователя")
            print("5. Сбросить пароль")
            print("0. Назад")

            choice = ConsoleIO.get_input("Выберите опцию")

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

    @log_action(action_description="Просмотр списка пользователей")
    def _view_users(self):
        users = self.user_repo.get_all()
        if not users:
            ConsoleIO.show_warning("В системе не найдено пользователей.")
            input("\nНажмите Enter для возврата...")
            return

        headers = ["ID", "Роль", "Имя пользователя", "Полное имя", "Группа/Предметы"]
        role_names = {"Admin": "Администратор", "Teacher": "Учитель", "Student": "Студент"}
        data = []
        for u in users:
            extra_info = ""
            if u.role == "Student" and u.group_id:
                group = self.group_repo.get_by_id(u.group_id) if self.group_repo else None
                extra_info = f"{group.name if group else 'Не найдена'}"
            elif u.role == "Teacher":
                # Показываем названия предметов и групп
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
                        parts.append(f"Группы: {', '.join(groups_names)}")
                    if subjects_names:
                        parts.append(f"Предметы: {', '.join(subjects_names)}")
                    extra_info = " | ".join(parts)
                else:
                    extra_info = "Не назначено"
            data.append([u.id, role_names.get(u.role, u.role), u.username, u.full_name, extra_info])
        ConsoleIO.draw_table(headers, data)
        input("\nНажмите Enter для возврата...")

    @log_action(action_description="Регистрация нового пользователя")
    def _register_user(self):
        ConsoleIO.show_header("Регистрация нового пользователя")
        existing_users = self.user_repo.get_all()

        # Выбор роли
        print("Выберите роль:")
        print("1. Администратор")
        print("2. Учитель")
        print("3. Студент")
        role_choice = ConsoleIO.get_input("Роль (1-3)")

        role_map = {"1": "Admin", "2": "Teacher", "3": "Student"}
        if role_choice not in role_map:
            ConsoleIO.show_error("Неверный выбор роли.")
            input("Нажмите Enter...")
            return

        role = role_map[role_choice]

        # Ввод логина
        while True:
            username = ConsoleIO.get_input("Имя пользователя (мин. 3 символа)")
            if Validator.is_valid_username(username, existing_users):
                break
            ConsoleIO.show_error("Имя пользователя слишком короткое или уже существует!")

        # Ввод пароля
        password = ConsoleIO.get_input("Пароль")

        # Ввод полного имени
        full_name = ConsoleIO.get_input("Полное имя")

        # Генерация ID
        max_id = max([u.id for u in existing_users]) if existing_users else 0
        new_id = max_id + 1

        # Создание пользователя с поддержкой новых полей
        if role == "Admin":
            new_user = Admin(new_id, username, password, full_name)
        elif role == "Teacher":
            # Для учителя можно назначить группы и предметы позже
            new_user = Teacher(new_id, username, password, full_name, [], [])
        else:
            # Для студента можно назначить группу позже
            group_id = None
            if self.group_repo:
                groups = self.group_repo.get_all()
                if groups:
                    headers = ["ID", "Название группы"]
                    data = [[g.id, g.name] for g in groups]
                    ConsoleIO.draw_table(headers, data)
                    group_input = ConsoleIO.get_input("Введите ID группы (или нажмите Enter, чтобы пропустить)")
                    if group_input and group_input.isdigit():
                        group_id = int(group_input)
            new_user = Student(new_id, username, password, full_name, group_id)

        self.user_repo.add(new_user)
        role_names = {"Admin": "Администратор", "Teacher": "Учитель", "Student": "Студент"}
        ConsoleIO.show_message(f"Пользователь '{username}' успешно зарегистрирован как {role_names.get(role, role)}.")
        input("Нажмите Enter...")

    @log_action(action_description="Редактирование пользователя")
    def _edit_user(self):
        """Редактирование пользователя: изменение имени, группы (для студентов), групп и предметов (для учителей)"""
        ConsoleIO.show_header("Редактирование пользователя")
        users = self.user_repo.get_all()
        
        if not users:
            ConsoleIO.show_warning("Пользователи не найдены.")
            input("Нажмите Enter...")
            return

        headers = ["ID", "Роль", "Имя пользователя", "Полное имя", "Группа/Предметы"]
        role_names = {"Admin": "Администратор", "Teacher": "Учитель", "Student": "Студент"}
        data = []
        for u in users:
            extra_info = ""
            if u.role == "Student" and u.group_id:
                group = self.group_repo.get_by_id(u.group_id) if self.group_repo else None
                extra_info = f"{group.name if group else 'Не найдена'}"
            elif u.role == "Teacher":
                # Показываем названия предметов и групп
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
                        parts.append(f"Группы: {', '.join(groups_names)}")
                    if subjects_names:
                        parts.append(f"Предметы: {', '.join(subjects_names)}")
                    extra_info = " | ".join(parts)
                else:
                    extra_info = "Не назначено"
            data.append([u.id, role_names.get(u.role, u.role), u.username, u.full_name, extra_info])
        ConsoleIO.draw_table(headers, data)

        user_id = ConsoleIO.get_input("Введите ID пользователя для редактирования")
        user = self.user_repo.get_by_id(user_id)

        if not user:
            ConsoleIO.show_error(f"Пользователь с ID {user_id} ({user_id}) не найден.")
            input("Нажмите Enter...")
            return

        ConsoleIO.show_header(f"Редактирование: {user.full_name} ({role_names.get(user.role, user.role)})")
        
        # Показываем текущую информацию
        print(f"Текущее имя пользователя: {user.username}")
        print(f"Текущее полное имя: {user.full_name}")
        print(f"Текущая роль: {role_names.get(user.role, user.role)}")
        
        # Изменение username
        new_username = ConsoleIO.get_input("Новое имя пользователя (или Enter, чтобы оставить без изменений)")
        if new_username:
            # Проверяем уникальность username
            existing_users = self.user_repo.get_all()
            if any(u.username == new_username and u.id != user.id for u in existing_users):
                ConsoleIO.show_error("Имя пользователя уже занято!")
                input("Нажмите Enter...")
                return
            if len(new_username) < 3:
                ConsoleIO.show_error("Имя пользователя должно содержать минимум 3 символа!")
                input("Нажмите Enter...")
                return
            user.username = new_username
        
        # Изменение полного имени
        new_full_name = ConsoleIO.get_input("Новое полное имя (или Enter, чтобы оставить без изменений)")
        if new_full_name:
            user.full_name = new_full_name

        # Изменение роли
        print("\nИзменить роль?")
        print("1. Администратор")
        print("2. Учитель")
        print("3. Студент")
        print("0. Оставить без изменений")
        role_choice = ConsoleIO.get_input("Выберите опцию (0-3)")
        
        role_changed = False
        if role_choice in ["1", "2", "3"]:
            role_map = {"1": "Admin", "2": "Teacher", "3": "Student"}
            new_role = role_map[role_choice]
            
            if new_role != user.role:
                role_changed = True
                old_role = user.role
                
                # Сохраняем текущие данные
                password_hash = user.get_password_hash()
                username = user.username
                full_name = user.full_name
                needs_change = user.needs_password_change
                
                # При смене роли создаем новый объект правильного типа
                # НЕ удаляем данные (оценки, посещаемость) - они привязаны к user.id и сохранятся
                if new_role == "Admin":
                    from domain.admin import Admin
                    user = Admin(user.id, username, password_hash, full_name, needs_change)
                elif new_role == "Teacher":
                    from domain.teacher import Teacher
                    # Сохраняем существующие группы и предметы, если они есть
                    assigned_groups = getattr(user, 'assigned_groups', []) or []
                    assigned_subjects = getattr(user, 'assigned_subjects', []) or []
                    user = Teacher(user.id, username, password_hash, full_name, assigned_subjects, assigned_groups, needs_change)
                elif new_role == "Student":
                    from domain.student import Student
                    # Сохраняем group_id, если он есть
                    group_id = getattr(user, 'group_id', None)
                    user = Student(user.id, username, password_hash, full_name, group_id, needs_change)
                
                ConsoleIO.show_status(f"Роль изменена с {role_names.get(old_role, old_role)} на {role_names.get(new_role, new_role)}. Данные пользователя (оценки, посещаемость) сохранены и будут доступны при возврате роли.", "info")

        # Для студентов: изменение группы
        if user.role == "Student":
            if self.group_repo:
                # Показываем текущую группу
                if user.group_id:
                    current_group = self.group_repo.get_by_id(user.group_id)
                    if current_group:
                        print(f"\nТекущая группа:")
                        headers = ["ID", "Название"]
                        data = [[current_group.id, current_group.name]]
                        ConsoleIO.draw_table(headers, data)
                    else:
                        print(f"\nТекущая группа: Не назначена (ID {user.group_id} не найден)")
                else:
                    print(f"\nТекущая группа: Не назначена")
                
                # Спрашиваем, хочет ли пользователь изменить группу
                change_group = ConsoleIO.get_input("Изменить группу? (y/n)")
                if change_group.lower() == "y":
                    groups = self.group_repo.get_all()
                    if groups:
                        print("\nДоступные группы:")
                        headers = ["ID", "Название"]
                        data = [[g.id, g.name] for g in groups]
                        ConsoleIO.draw_table(headers, data)
                        group_input = ConsoleIO.get_input("Введите новый ID группы (или Enter, чтобы убрать группу)")
                        if group_input:
                            if group_input.isdigit():
                                new_group_id = int(group_input)
                                if self.group_repo.get_by_id(new_group_id):
                                    user.group_id = new_group_id
                                    group = self.group_repo.get_by_id(new_group_id)
                                    ConsoleIO.show_message(f"Группа изменена на '{group.name}' (ID: {new_group_id}: {group.name}).")
                                else:
                                    group = self.group_repo.get_by_id(new_group_id) if self.group_repo else None
                                    ConsoleIO.show_error(f"Группа с ID {new_group_id} ({group.name if group else 'не найдена'}) не найдена.")
                                    input("Нажмите Enter...")
                                    return
                            else:
                                ConsoleIO.show_error("Неверный ID группы.")
                                input("Нажмите Enter...")
                                return
                        else:
                            # Убираем группу
                            user.group_id = None
                            ConsoleIO.show_message("Группа удалена.")
                    else:
                        ConsoleIO.show_warning("Нет доступных групп.")

        # Для учителей: управление группами и предметами
        elif user.role == "Teacher":
            if self.group_repo and self.subject_repo:
                # Управление группами
                # Показываем текущие группы с названиями
                if user.assigned_groups:
                    print("\nТекущие группы:")
                    current_groups_data = []
                    for group_id in user.assigned_groups:
                        group = self.group_repo.get_by_id(group_id)
                        if group:
                            current_groups_data.append([group.id, group.name])
                    if current_groups_data:
                        headers = ["ID", "Название"]
                        ConsoleIO.draw_table(headers, current_groups_data)
                else:
                    print("\nТекущие группы: Нет")
                
                groups = self.group_repo.get_all()
                if groups:
                    print("\n1. Добавить группу")
                    print("2. Удалить группу")
                    group_choice = ConsoleIO.get_input("Выберите опцию (или Enter, чтобы пропустить)")
                    
                    if group_choice == "1":
                        # Показываем только группы, которые еще не добавлены
                        available_groups = [g for g in groups if g.id not in (user.assigned_groups or [])]
                        if available_groups:
                            print("\nДоступные группы для добавления:")
                            headers = ["ID", "Название"]
                            data = [[g.id, g.name] for g in available_groups]
                            ConsoleIO.draw_table(headers, data)
                            group_id_input = ConsoleIO.get_input("Введите ID группы для добавления")
                            if group_id_input and group_id_input.isdigit():
                                group_id = int(group_id_input)
                                if self.group_repo.get_by_id(group_id):
                                    if group_id not in (user.assigned_groups or []):
                                        if user.assigned_groups is None:
                                            user.assigned_groups = []
                                        user.assigned_groups.append(group_id)
                                        group = self.group_repo.get_by_id(group_id)
                                        ConsoleIO.show_message(f"Группа '{group.name}' (ID: {group_id}: {group.name}) добавлена.")
                                    else:
                                        ConsoleIO.show_warning("Группа уже прикреплена.")
                                else:
                                    ConsoleIO.show_error("Группа не найдена.")
                        else:
                            ConsoleIO.show_warning("Нет доступных групп для добавления.")
                    elif group_choice == "2":
                        # Показываем только группы, которые уже добавлены
                        if user.assigned_groups:
                            print("\nГруппы для удаления:")
                            groups_to_remove = []
                            for group_id in user.assigned_groups:
                                group = self.group_repo.get_by_id(group_id)
                                if group:
                                    groups_to_remove.append([group.id, group.name])
                            if groups_to_remove:
                                headers = ["ID", "Название"]
                                ConsoleIO.draw_table(headers, groups_to_remove)
                                group_id_input = ConsoleIO.get_input("Введите ID группы для удаления")
                                if group_id_input and group_id_input.isdigit():
                                    group_id = int(group_id_input)
                                    if group_id in user.assigned_groups:
                                        group = self.group_repo.get_by_id(group_id)
                                        user.assigned_groups.remove(group_id)
                                        ConsoleIO.show_message(f"Группа '{group.name}' (ID: {group_id}: {group.name}) удалена.")
                                    else:
                                        ConsoleIO.show_error("Группа не прикреплена к этому учителю.")
                        else:
                            ConsoleIO.show_warning("Нет групп для удаления.")

                # Управление предметами
                # Показываем текущие предметы с названиями
                if user.assigned_subjects:
                    print("\nТекущие предметы:")
                    current_subjects_data = []
                    for subject_id in user.assigned_subjects:
                        subject = self.subject_repo.get_by_id(subject_id)
                        if subject:
                            current_subjects_data.append([subject.id, subject.name])
                    if current_subjects_data:
                        headers = ["ID", "Название"]
                        ConsoleIO.draw_table(headers, current_subjects_data)
                else:
                    print("\nТекущие предметы: Нет")
                
                subjects = self.subject_repo.get_all()
                if subjects:
                    print("\n1. Добавить предмет")
                    print("2. Удалить предмет")
                    subject_choice = ConsoleIO.get_input("Выберите опцию (или Enter, чтобы пропустить)")
                    
                    if subject_choice == "1":
                        # Показываем только предметы, которые еще не добавлены
                        available_subjects = [s for s in subjects if s.id not in (user.assigned_subjects or [])]
                        if available_subjects:
                            print("\nДоступные предметы для добавления:")
                            headers = ["ID", "Название"]
                            data = [[s.id, s.name] for s in available_subjects]
                            ConsoleIO.draw_table(headers, data)
                            subject_id_input = ConsoleIO.get_input("Введите ID предмета для добавления")
                            if subject_id_input and subject_id_input.isdigit():
                                subject_id = int(subject_id_input)
                                if self.subject_repo.get_by_id(subject_id):
                                    if subject_id not in (user.assigned_subjects or []):
                                        if user.assigned_subjects is None:
                                            user.assigned_subjects = []
                                        user.assigned_subjects.append(subject_id)
                                        subject = self.subject_repo.get_by_id(subject_id)
                                        ConsoleIO.show_message(f"Предмет '{subject.name}' (ID: {subject_id}: {subject.name}) добавлен.")
                                    else:
                                        ConsoleIO.show_warning("Предмет уже прикреплен.")
                                else:
                                    ConsoleIO.show_error("Предмет не найден.")
                        else:
                            ConsoleIO.show_warning("Нет доступных предметов для добавления.")
                    elif subject_choice == "2":
                        # Показываем только предметы, которые уже добавлены
                        if user.assigned_subjects:
                            print("\nПредметы для удаления:")
                            subjects_to_remove = []
                            for subject_id in user.assigned_subjects:
                                subject = self.subject_repo.get_by_id(subject_id)
                                if subject:
                                    subjects_to_remove.append([subject.id, subject.name])
                            if subjects_to_remove:
                                headers = ["ID", "Название"]
                                ConsoleIO.draw_table(headers, subjects_to_remove)
                                subject_id_input = ConsoleIO.get_input("Введите ID предмета для удаления")
                                if subject_id_input and subject_id_input.isdigit():
                                    subject_id = int(subject_id_input)
                                    if subject_id in user.assigned_subjects:
                                        subject = self.subject_repo.get_by_id(subject_id)
                                        user.assigned_subjects.remove(subject_id)
                                        ConsoleIO.show_message(f"Предмет '{subject.name}' (ID: {subject_id}: {subject.name}) удален.")
                                    else:
                                        ConsoleIO.show_error("Предмет не прикреплен к этому учителю.")
                        else:
                            ConsoleIO.show_warning("Нет предметов для удаления.")

        # Сохраняем изменения
        # Если роль изменилась, нужно убедиться, что объект правильного типа
        self.user_repo.update(user)
        ConsoleIO.show_message(f"Пользователь '{user.username}' успешно обновлен.")
        if role_changed:
            ConsoleIO.show_status("Примечание: Оценки и посещаемость пользователя сохранены и будут доступны при возврате соответствующей роли.", "info")
        input("Нажмите Enter...")

    @log_action(action_description="Удаление пользователя")
    def _delete_user(self):
        ConsoleIO.show_header("Удаление пользователя")
        users = self.user_repo.get_all()
        
        if not users:
            ConsoleIO.show_warning("Нет пользователей для удаления.")
            input("Нажмите Enter...")
            return

        headers = ["ID", "Роль", "Имя пользователя", "Полное имя"]
        role_names = {"Admin": "Администратор", "Teacher": "Учитель", "Student": "Студент"}
        data = [[u.id, role_names.get(u.role, u.role), u.username, u.full_name] for u in users]
        ConsoleIO.draw_table(headers, data)

        user_id = ConsoleIO.get_input("Введите ID пользователя для удаления")
        user = self.user_repo.get_by_id(user_id)

        if not user:
            ConsoleIO.show_error(f"Пользователь с ID {user_id} не найден.")
            input("Нажмите Enter...")
            return

        # Подтверждение
        confirm = ConsoleIO.get_input(f"Удалить пользователя '{user.username}'? (y/n)").lower()
        if confirm == "y":
            self.user_repo.delete(user_id)
            ConsoleIO.show_message(f"Пользователь '{user.username}' успешно удален.")
        else:
            ConsoleIO.show_status("Удаление отменено.", "info")
        input("Нажмите Enter...")

    @log_action(action_description="Сброс пароля пользователя")
    def _reset_password(self):
        ConsoleIO.show_header("Сброс пароля")
        users = self.user_repo.get_all()
        
        if not users:
            ConsoleIO.show_warning("Пользователи не найдены.")
            input("Нажмите Enter...")
            return

        headers = ["ID", "Роль", "Имя пользователя", "Полное имя"]
        role_names = {"Admin": "Администратор", "Teacher": "Учитель", "Student": "Студент"}
        data = [[u.id, role_names.get(u.role, u.role), u.username, u.full_name] for u in users]
        ConsoleIO.draw_table(headers, data)

        user_id = ConsoleIO.get_input("Введите ID пользователя")
        user = self.user_repo.get_by_id(user_id)

        if not user:
            ConsoleIO.show_error(f"Пользователь с ID {user_id} не найден.")
            input("Нажмите Enter...")
            return

        new_password = ConsoleIO.get_input("Введите новый пароль")
        # При сбросе пароля устанавливаем флаг needs_password_change
        self.user_repo.update_password(user_id, new_password, needs_change=True)
        ConsoleIO.show_message(f"Пароль сброшен для пользователя '{user.username}'. Пользователь должен изменить пароль при следующем входе.")
        input("Нажмите Enter...")

    @log_action(action_description="Просмотр глобальной статистики")
    def _global_stats(self):
        ConsoleIO.show_header("Панель глобальной статистики")
        
        if not self.grade_repo:
            ConsoleIO.show_warning("Репозиторий оценок недоступен.")
            input("Нажмите Enter...")
            return

        stats = self.analytics.get_system_summary(self.user_repo, self.grade_repo)
        
        print(f"\n{'Метрика':<30} | {'Значение':<15}")
        print("-" * 50)
        print(f"{'Всего пользователей':<30} | {stats['total_users']:<15}")
        print(f"{'Количество студентов':<30} | {stats['students_count']:<15}")
        print(f"{'Средний балл (школа)':<30} | {stats['avg_score']:<15}")
        
        input("\nНажмите Enter для возврата...")

    @log_action(action_description="Просмотр системных логов")
    def _view_logs(self):
        ConsoleIO.show_header("Системные логи (Аудит)")
        
        filter_username = ConsoleIO.get_input("Фильтр по имени пользователя (или нажмите Enter для всех)")
        filter_username = filter_username.strip() if filter_username else None

        try:
            with open("logs.txt", "r", encoding="utf-8") as f:
                logs = f.readlines()
                
            if not logs:
                ConsoleIO.show_warning("Логи пусты.")
                input("\nНажмите Enter для возврата...")
                return

            # Фильтрация по username
            if filter_username:
                logs = [line for line in logs if f"User: {filter_username}" in line]
                if not logs:
                    ConsoleIO.show_warning(f"Логи для пользователя '{filter_username}' не найдены.")
                    input("\nНажмите Enter для возврата...")
                    return

            # Показываем последние 50 записей
            display_logs = logs[-50:] if len(logs) > 50 else logs
            
            print(f"\n{'Время':<20} | {'Пользователь':<20} | {'Действие'}")
            print("-" * 80)
            for line in display_logs:
                line = line.strip()
                if line:
                    # Парсим строку лога [timestamp] User: username | Action: action
                    # Формат: [2026-01-26 02:31:57] User: admin | Action: Просмотр списка пользователей
                    if " | " in line:
                        # Извлекаем время из начала строки
                        time_part = ""
                        if line.startswith("[") and "]" in line:
                            time_end = line.index("]")
                            time_part = line[1:time_end].strip()
                            # Убираем время из строки для дальнейшего парсинга
                            line = line[time_end + 1:].strip()
                        
                        # Теперь парсим оставшуюся часть
                        parts = line.split(" | ")
                        
                        # Извлекаем пользователя
                        user_part = "Неизвестно"
                        for part in parts:
                            if "User: " in part:
                                user_part = part.replace("User: ", "").strip()
                                break
                        
                        # Извлекаем действие
                        action_part = "Неизвестно"
                        for part in parts:
                            if "Action: " in part:
                                action_part = part.replace("Action: ", "").strip()
                                break
                        
                        # Выводим только извлеченные компоненты
                        print(f"{time_part:<20} | {user_part:<20} | {action_part}")
                else:
                        print(line)
        except FileNotFoundError:
            ConsoleIO.show_error("Файл logs.txt не найден.")
        
        input("\nНажмите Enter для возврата...")

    @log_action(action_description="Создание резервной копии базы данных")
    def _database_backup(self):
        ConsoleIO.show_header("Резервное копирование базы данных")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = f"backups/{timestamp}"
        os.makedirs(backup_dir, exist_ok=True)

        # Копируем все JSON файлы из data/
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
            ConsoleIO.show_message(f"Резервная копия успешно создана в: {backup_dir}")
            ConsoleIO.show_status(f"Файлы скопированы: {', '.join(copied_files)}", "info")
        else:
            ConsoleIO.show_warning("Файлы данных для резервного копирования не найдены.")
        
        input("Нажмите Enter...")

    def _manage_groups(self):
        """CRUD для групп"""
        if not self.group_repo:
            ConsoleIO.show_error("Репозиторий групп недоступен.")
            input("Нажмите Enter...")
            return

        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("Управление группами")
            print("1. Список групп")
            print("2. Создать группу")
            print("3. Удалить группу")
            print("0. Назад")

            choice = ConsoleIO.get_input("Выберите опцию")
            
            if choice == "1":
                groups = self.group_repo.get_all()
                if groups:
                    headers = ["ID", "Название", "Предметов в плане"]
                    data = []
                    for g in groups:
                        subject_count = len(g.curriculum_subject_ids)
                        data.append([g.id, g.name, f"{subject_count} предметов"])
                    ConsoleIO.draw_table(headers, data)
                else:
                    ConsoleIO.show_warning("Группы не найдены.")
                input("\nНажмите Enter...")
            
            elif choice == "2":
                name = ConsoleIO.get_input("Название группы")
                if name:
                    groups = self.group_repo.get_all()
                    max_id = max([g.id for g in groups]) if groups else 0
                    from domain.group import Group
                    new_group = Group(group_id=max_id + 1, name=name, curriculum_subject_ids=[])
                    self.group_repo.add(new_group)
                    ConsoleIO.show_message(f"Группа '{name}' успешно создана.")
                input("Нажмите Enter...")
            
            elif choice == "3":
                groups = self.group_repo.get_all()
                if groups:
                    headers = ["ID", "Название"]
                    data = [[g.id, g.name] for g in groups]
                    ConsoleIO.draw_table(headers, data)
                    group_id = ConsoleIO.get_input("Введите ID группы для удаления")
                    
                    # Валидация: проверка существования группы
                    if group_id and group_id.isdigit():
                        group_to_delete = self.group_repo.get_by_id(group_id)
                        if not group_to_delete:
                            ConsoleIO.show_error(f"Группа с ID {group_id} не существует!")
                            input("Нажмите Enter...")
                            continue
                        
                        if ConsoleIO.confirm_action(f"Удалить группу '{group_to_delete.name}' (ID: {group_id}: {group_to_delete.name})?"):
                            self.group_repo.delete(group_id)
                            ConsoleIO.show_message("Группа удалена.")
                    else:
                        ConsoleIO.show_error("Неверный ID группы. Пожалуйста, введите число.")
                else:
                    ConsoleIO.show_warning("Нет групп для удаления.")
                input("Нажмите Enter...")
            
            elif choice == "0":
                break

    def _manage_subjects(self):
        """CRUD для предметов"""
        if not self.subject_repo:
            ConsoleIO.show_error("Репозиторий предметов недоступен.")
            input("Нажмите Enter...")
            return

        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("Управление предметами")
            print("1. Список предметов")
            print("2. Создать предмет")
            print("3. Удалить предмет")
            print("0. Назад")

            choice = ConsoleIO.get_input("Выберите опцию")
            
            if choice == "1":
                subjects = self.subject_repo.get_all()
                if subjects:
                    headers = ["ID", "Название"]
                    data = [[s.id, s.name] for s in subjects]
                    ConsoleIO.draw_table(headers, data)
                else:
                    ConsoleIO.show_warning("Предметы не найдены.")
                input("\nНажмите Enter...")
            
            elif choice == "2":
                name = ConsoleIO.get_input("Название предмета")
                if name:
                    subjects = self.subject_repo.get_all()
                    max_id = max([s.id for s in subjects]) if subjects else 0
                    from domain.subject import Subject
                    new_subject = Subject(subject_id=max_id + 1, name=name)
                    self.subject_repo.add(new_subject)
                    ConsoleIO.show_message(f"Предмет '{name}' успешно создан.")
                input("Нажмите Enter...")
            
            elif choice == "3":
                subjects = self.subject_repo.get_all()
                if subjects:
                    headers = ["ID", "Название"]
                    data = [[s.id, s.name] for s in subjects]
                    ConsoleIO.draw_table(headers, data)
                    subject_id = ConsoleIO.get_input("Введите ID предмета для удаления")
                    
                    # Валидация: проверка существования предмета
                    if subject_id and subject_id.isdigit():
                        subject_to_delete = self.subject_repo.get_by_id(subject_id)
                        if not subject_to_delete:
                            ConsoleIO.show_error(f"Предмет с ID {subject_id} не существует!")
                            subjects_list = ", ".join([f"{s.id}: {s.name}" for s in subjects])
                            ConsoleIO.show_status(f"Доступные предметы: {subjects_list}", "info")
                            input("Нажмите Enter...")
                            continue
                        
                        if ConsoleIO.confirm_action(f"Удалить предмет '{subject_to_delete.name}' (ID: {subject_id}: {subject_to_delete.name})?"):
                            self.subject_repo.delete(subject_id)
                            ConsoleIO.show_message("Предмет удален.")
                    else:
                        ConsoleIO.show_error("Неверный ID предмета. Пожалуйста, введите число.")
                else:
                    ConsoleIO.show_warning("Нет предметов для удаления.")
                input("Нажмите Enter...")
            
            elif choice == "0":
                break

    def _manage_curriculum(self):
        """Управление учебными планами (назначение предметов группам)"""
        if not self.group_repo or not self.subject_repo:
            ConsoleIO.show_error("Репозитории недоступны.")
            input("Нажмите Enter...")
            return

        # Выбор группы
        groups = self.group_repo.get_all()
        if not groups:
            ConsoleIO.show_warning("Группы не найдены. Сначала создайте группы.")
            input("Нажмите Enter...")
            return

        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("Управление учебными планами")
            
            headers = ["ID", "Название"]
            data = [[g.id, g.name] for g in groups]
            ConsoleIO.draw_table(headers, data)
            
            group_id = ConsoleIO.get_input("Выберите ID группы (или '0' для возврата)")
            
            if group_id == "0":
                break
            
            # Валидация: проверка существования группы
            if not group_id or not group_id.isdigit():
                ConsoleIO.show_error("Неверный ID группы. Пожалуйста, введите число.")
                input("Нажмите Enter...")
                continue
            
            group = self.group_repo.get_by_id(group_id)
            
            if not group:
                ConsoleIO.show_error(f"Группа с ID {group_id} не существует!")
                groups_list = ", ".join([f"{g.id}: {g.name}" for g in groups])
                ConsoleIO.show_status(f"Доступные группы: {groups_list}", "info")
                input("Нажмите Enter...")
                continue

            # Управление учебным планом для выбранной группы
            while True:
                ConsoleIO.clear_screen()
                ConsoleIO.show_header(f"Учебный план для группы: {group.name}")
                
                # Показываем текущие предметы в плане
                current_subjects = []
                all_subjects = self.subject_repo.get_all()
                for subj_id in group.curriculum_subject_ids:
                    subj = self.subject_repo.get_by_id(subj_id)
                    if subj:
                        current_subjects.append(subj)
                
                if current_subjects:
                    print("\nТекущие предметы в учебном плане:")
                    headers = ["ID", "Название"]
                    data = [[s.id, s.name] for s in current_subjects]
                    ConsoleIO.draw_table(headers, data)
                else:
                    ConsoleIO.show_warning("В учебном плане пока нет предметов.")
                
                print("\n1. Добавить предмет в учебный план")
                print("2. Удалить предмет из учебного плана")
                print("0. Назад")
                print()  # Пустая строка перед вводом
                
                import sys
                sys.stdout.flush()  # Принудительный вывод перед вводом
                
                choice = ConsoleIO.get_input("Выберите опцию")
                
                if choice == "1":
                    # Показываем все доступные предметы (которые еще не в плане)
                    available_subjects = [s for s in all_subjects if s.id not in group.curriculum_subject_ids]
                    if available_subjects:
                        ConsoleIO.clear_screen()
                        ConsoleIO.show_header("Добавление предмета в учебный план")
                        print("\nДоступные предметы для добавления:")
                        headers = ["ID", "Название"]
                        data = [[s.id, s.name] for s in available_subjects]
                        ConsoleIO.draw_table(headers, data)
                        subject_id = ConsoleIO.get_input("Введите ID предмета для добавления")
                        
                        # Валидация: проверка существования предмета
                        if subject_id and subject_id.isdigit():
                            subject_id_int = int(subject_id)
                            subject_to_add = self.subject_repo.get_by_id(subject_id_int)
                            
                            if not subject_to_add:
                                ConsoleIO.show_error(f"Предмет с ID {subject_id} не существует!")
                                subjects_list = ", ".join([f"{s.id}: {s.name}" for s in available_subjects])
                                ConsoleIO.show_status(f"Доступные предметы: {subjects_list}", "info")
                                input("Нажмите Enter...")
                                continue
                            
                            if subject_id_int not in group.curriculum_subject_ids:
                                group.curriculum_subject_ids.append(subject_id_int)
                                self.group_repo.update(group)
                                ConsoleIO.show_message(f"Предмет '{subject_to_add.name}' добавлен в учебный план.")
                            else:
                                ConsoleIO.show_error("Предмет уже в учебном плане.")
                        else:
                            ConsoleIO.show_error("Неверный ID предмета. Пожалуйста, введите число.")
                    else:
                        ConsoleIO.show_warning("Нет доступных предметов для добавления.")
                    input("Нажмите Enter...")
                
                elif choice == "2":
                    if current_subjects:
                        headers = ["ID", "Название"]
                        data = [[s.id, s.name] for s in current_subjects]
                        ConsoleIO.draw_table(headers, data)
                        subject_id = ConsoleIO.get_input("Введите ID предмета для удаления")
                        
                        # Валидация: проверка существования предмета в curriculum
                        if subject_id and subject_id.isdigit():
                            subject_id_int = int(subject_id)
                            subject_to_remove = self.subject_repo.get_by_id(subject_id_int)
                            
                            if not subject_to_remove:
                                ConsoleIO.show_error(f"Предмет с ID {subject_id} не существует!")
                                subjects_list = ", ".join([f"{s.id}: {s.name}" for s in current_subjects])
                                ConsoleIO.show_status(f"Доступные предметы в учебном плане: {subjects_list}", "info")
                                input("Нажмите Enter...")
                                continue
                            
                            if subject_id_int in group.curriculum_subject_ids:
                                group.curriculum_subject_ids.remove(subject_id_int)
                                self.group_repo.update(group)
                                ConsoleIO.show_message(f"Предмет '{subject_to_remove.name}' удален из учебного плана.")
                            else:
                                ConsoleIO.show_error(f"Предмет с ID {subject_id} не входит в учебный план этой группы.")
                                current_subjects_names = []
                                for subj_id in group.curriculum_subject_ids:
                                    subj = self.subject_repo.get_by_id(subj_id)
                                    if subj:
                                        current_subjects_names.append(f"{subj.id}: {subj.name}")
                                subjects_list = ", ".join(current_subjects_names) if current_subjects_names else "нет"
                                ConsoleIO.show_status(f"Текущие предметы в учебном плане: {subjects_list}", "info")
                        else:
                            ConsoleIO.show_error("Неверный ID предмета. Пожалуйста, введите число.")
                    else:
                        ConsoleIO.show_warning("Нет предметов для удаления.")
                    input("Нажмите Enter...")
                
                elif choice == "0":
                    break

    def _manage_notice_board(self):
        """Управление доской объявлений"""
        if not self.announcement_repo:
            ConsoleIO.show_error("Репозиторий объявлений недоступен.")
            input("Нажмите Enter...")
            return

        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header("Управление доской объявлений")
            print("1. Просмотр объявлений")
            print("2. Создать объявление")
            print("3. Удалить объявление")
            print("0. Назад")

            choice = ConsoleIO.get_input("Выберите опцию")
            
            if choice == "1":
                announcements = self.announcement_repo.get_all()
                if announcements:
                    headers = ["ID", "Сообщение", "Автор", "Дата"]
                    data = [[a.id, a.message[:50] + "..." if len(a.message) > 50 else a.message, 
                            a.author, a.date] for a in announcements]
                    ConsoleIO.draw_table(headers, data)
                else:
                    ConsoleIO.show_warning("Объявления не найдены.")
                input("\nНажмите Enter...")
            
            elif choice == "2":
                message = ConsoleIO.get_input("Текст объявления")
                if message:
                    # Очищаем сообщение от проблемных символов
                    try:
                        # Проверяем, что сообщение можно закодировать в UTF-8
                        message.encode('utf-8')
                    except UnicodeEncodeError:
                        # Если есть проблема, заменяем проблемные символы
                        message = message.encode('utf-8', errors='replace').decode('utf-8')
                    
                    announcements = self.announcement_repo.get_all()
                    max_id = max([a.id for a in announcements]) if announcements else 0
                    from domain.announcement import Announcement
                    new_announcement = Announcement(announcement_id=max_id + 1, message=message, author=self.current_user.full_name)
                    self.announcement_repo.add(new_announcement)
                    ConsoleIO.show_message("Объявление успешно создано.")
                input("Нажмите Enter...")
            
            elif choice == "3":
                announcements = self.announcement_repo.get_all()
                if announcements:
                    headers = ["ID", "Сообщение", "Автор"]
                    data = [[a.id, a.message[:40] + "...", a.author] for a in announcements]
                    ConsoleIO.draw_table(headers, data)
                    ann_id = ConsoleIO.get_input("Введите ID объявления для удаления")
                    if ConsoleIO.confirm_action(f"Удалить объявление с ID {ann_id}?"):
                        self.announcement_repo.delete(ann_id)
                        ConsoleIO.show_message("Объявление удалено.")
                else:
                    ConsoleIO.show_warning("Нет объявлений для удаления.")
                input("Нажмите Enter...")
            
            elif choice == "0":
                break

    @log_action(action_description="Миграция паролей в хешированный формат")
    def _migrate_passwords(self):
        """Миграция всех паролей в хешированные (одна операция для всех пользователей)"""
        ConsoleIO.show_header("Миграция паролей в хешированный формат")
        
        users = self.user_repo.get_all()
        if not users:
            ConsoleIO.show_warning("Пользователи не найдены.")
            input("Нажмите Enter...")
            return

        # Подсчитываем, сколько паролей нужно мигрировать
        unhashed_count = sum(1 for u in users if not u.is_password_hashed())
        
        if unhashed_count == 0:
            ConsoleIO.show_message("Все пароли уже хешированы!")
            input("Нажмите Enter...")
            return

        ConsoleIO.show_status(f"Найдено {unhashed_count} пользователей с нехешированными паролями.", "info")
        ConsoleIO.show_status(f"Всего пользователей: {len(users)}", "info")
        
        if not ConsoleIO.confirm_action(f"Мигрировать {unhashed_count} паролей в хешированный формат?"):
            ConsoleIO.show_status("Миграция отменена.", "info")
            input("Нажмите Enter...")
            return

        # Мигрируем пароли
        migrated = 0
        raw_data = self.user_repo._load_raw_data()
        for user in users:
            if not user.is_password_hashed():
                # Получаем текущий пароль (не хешированный)
                current_password = user.get_password_hash()
                # Хешируем его
                hashed_password = User.hash_password(current_password)
                # Обновляем в данных
                for item in raw_data:
                    if str(item['id']) == str(user.id):
                        item['password_hash'] = hashed_password
                        # Удаляем старое поле password, если есть
                        if 'password' in item:
                            del item['password']
                        break
                migrated += 1

        # Сохраняем все изменения
        with open(self.user_repo.file_path, "w", encoding="utf-8") as f:
            import json
            json.dump(raw_data, f, indent=4, ensure_ascii=False)

        ConsoleIO.show_message(f"Успешно мигрировано {migrated} паролей в хешированный формат!")
        ConsoleIO.show_status("Все пароли теперь безопасно хешированы.", "ok")
        input("Нажмите Enter...")