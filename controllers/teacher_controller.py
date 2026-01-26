from ui.console_io import ConsoleIO
from common.decorators.require_role import require_role
from common.decorators.log_action import log_action
from common.validators import Validator
from services.analytics_service import AnalyticsService


class TeacherController:
    def __init__(self, user_repo, add_grade_uc, mark_attn_uc, grade_service, attn_service, 
                 grade_repo=None, attn_repo=None, report_service=None, 
                 group_repo=None, subject_repo=None):
        self.user_repo = user_repo
        self.add_grade_uc = add_grade_uc
        self.mark_attn_uc = mark_attn_uc
        self.grade_service = grade_service
        self.attn_service = attn_service
        self.grade_repo = grade_repo
        self.attn_repo = attn_repo
        self.report_service = report_service
        self.group_repo = group_repo
        self.subject_repo = subject_repo
        self.analytics = AnalyticsService()
        self.current_user = None

    @require_role(["Teacher"])
    def run_teacher_menu(self, user):
        self.current_user = user
        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header(f"║ РАБОЧАЯ ОБЛАСТЬ УЧИТЕЛЯ - {user.full_name} ║")
            print("1. Отметить посещаемость (Пошагово)")
            print("2. Добавить оценку (Пошагово)")
            print("3. Массовая отметка посещаемости")
            print("4. Аналитика группы")
            print("5. Анализ трендов")
            print("6. Топ/Отстающие студенты")
            print("7. Поиск студентов")
            print("8. Экспорт отчетов")
            print("0. Вернуться в главное меню")

            choice = ConsoleIO.get_input("Выберите опцию")

            if choice == "1":
                self._mark_attendance_drilldown()
            elif choice == "2":
                self._add_grade_drilldown()
            elif choice == "3":
                self._bulk_mark_attendance()
            elif choice == "4":
                self._group_analytics()
            elif choice == "5":
                self._trend_analysis()
            elif choice == "6":
                self._top_bottom_students()
            elif choice == "7":
                self._search_students()
            elif choice == "8":
                self._export_reports()
            elif choice == "0":
                break

    def _get_student_selection(self):
        students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        print("\n--- Список студентов ---")
        for s in students:
            group_info = ""
            if s.group_id and self.group_repo:
                group = self.group_repo.get_by_id(s.group_id)
                if group:
                    group_info = f" | Группа: {group.name}"
            print(f"ID: {s.id} | Имя: {s.full_name}{group_info}")

        while True:
            sid = ConsoleIO.get_input("Введите ID студента (или '0' для отмены)")
            if sid == "0":
                return None

            # Проверяем, существует ли такой студент
            student = self.user_repo.get_by_id(sid)
            if student and student.role == "Student":
                return sid
            else:
                ConsoleIO.show_error(f"Студент с ID {sid} не найден. Попробуйте снова.")

    @log_action(action_description="Отметка посещаемости студента")
    def _mark_attendance(self):
        student_id = self._get_student_selection()
        if not student_id:
            return

        # Валидация существования студента
        if not Validator.student_exists(student_id, self.user_repo):
            ConsoleIO.show_error(f"Студент с ID {student_id} не существует.")
            input("Нажмите Enter...")
            return

        # Валидация даты
        while True:
            date = ConsoleIO.get_input("Дата (ГГГГ-ММ-ДД)")
            if Validator.is_valid_date(date):
                break
            ConsoleIO.show_error("Неверная дата! Используйте формат ГГГГ-ММ-ДД (например, 2024-05-20) и убедитесь, что дата существует.")

        # Валидация статуса
        while True:
            status = ConsoleIO.get_input("Статус (1 - Присутствует, 0 - Отсутствует)")
            if status in ["1", "0"]:
                break
            ConsoleIO.show_error("Пожалуйста, введите только 1 или 0.")

        status_str = "Present" if status == "1" else "Absent"

        self.mark_attn_uc.execute(student_id, date, status_str, self.current_user)
        ConsoleIO.show_message("Посещаемость отмечена!")
        input("Нажмите Enter...")

    @log_action(action_description="Добавление оценки студенту")
    def _add_grade(self):
        student_id = self._get_student_selection()
        if not student_id:
            return

        # Валидация существования студента
        if not Validator.student_exists(student_id, self.user_repo):
            ConsoleIO.show_error(f"Студент с ID {student_id} не существует.")
            input("Нажмите Enter...")
            return

        subject = ConsoleIO.get_input("Предмет")

        # Валидация оценки
        while True:
            grade = ConsoleIO.get_input("Оценка (0-100)")
            if Validator.is_valid_score(grade):
                break
            ConsoleIO.show_error("Неверная оценка! Должно быть число от 0 до 100.")

        self.add_grade_uc.execute(student_id, subject, grade, self.current_user)
        ConsoleIO.show_message("Оценка добавлена!")
        input("Нажмите Enter...")

    def _group_analytics(self):
        ConsoleIO.show_header("Панель аналитики группы")
        
        if not self.grade_repo or not self.attn_repo:
            ConsoleIO.show_warning("Репозитории недоступны для аналитики.")
            input("Нажмите Enter...")
            return

        if not self.current_user:
            ConsoleIO.show_warning("Пользователь не определен.")
            input("Нажмите Enter...")
            return

        # Получаем предметы учителя
        teacher_subjects = []
        if hasattr(self.current_user, 'assigned_subjects') and self.current_user.assigned_subjects:
            if self.subject_repo:
                for subj_id in self.current_user.assigned_subjects:
                    subject = self.subject_repo.get_by_id(subj_id)
                    if subject:
                        teacher_subjects.append(subject.name)
        
        if not teacher_subjects:
            ConsoleIO.show_warning("У вас нет назначенных предметов.")
            input("Нажмите Enter...")
            return

        # Получаем группы учителя
        teacher_groups = []
        if hasattr(self.current_user, 'assigned_groups') and self.current_user.assigned_groups:
            teacher_groups = self.current_user.assigned_groups

        # Фильтруем студентов: только из групп учителя
        all_students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        if teacher_groups:
            students = [s for s in all_students if s.group_id in teacher_groups]
        else:
            students = all_students
        
        if not students:
            ConsoleIO.show_warning("Студенты не найдены в ваших группах.")
            input("Нажмите Enter...")
            return

        # Собираем данные для каждого студента
        table_data = []
        status_translations = {
            "EXCELLENT": "ОТЛИЧНО",
            "AT RISK": "В ЗОНЕ РИСКА",
            "CRITICAL RISK": "КРИТИЧЕСКИЙ РИСК",
            "GOOD / STABLE": "ХОРОШО / СТАБИЛЬНО"
        }
        
        teacher_id = self.current_user.id
        
        for student in students:
            # Фильтруем оценки только по предметам учителя
            all_grades = self.grade_repo.get_by_student(student.id)
            filtered_grades = [g for g in all_grades if g.subject in teacher_subjects]
            
            if filtered_grades:
                avg_grade = sum(float(g.grade) for g in filtered_grades) / len(filtered_grades)
            else:
                avg_grade = 0.0
            
            # Фильтруем посещаемость только по записям этого учителя
            all_attendance = self.attn_repo.get_by_student(student.id)
            filtered_attendance = [a for a in all_attendance if a.teacher_id == teacher_id]
            
            if filtered_attendance:
                present = sum(1 for r in filtered_attendance if r.status == "Present")
                attn_pct = (present / len(filtered_attendance)) * 100
            else:
                attn_pct = 0.0
            
            status = self.analytics.get_academic_status(avg_grade, attn_pct)
            status_ru = status_translations.get(status, status)
            
            # Определяем индикатор риска
            risk_indicator = "✅" if status == "EXCELLENT" else ("⚠️" if "RISK" in status else "•")
            
            table_data.append([
                student.id,
                student.full_name,
                f"{avg_grade:.2f}",
                f"{attn_pct:.1f}%",
                status_ru,
                risk_indicator
            ])

        headers = ["ID", "Имя студента", "Средний балл", "Посещаемость %", "Статус", "Риск"]
        ConsoleIO.draw_table(headers, table_data)
        input("\nНажмите Enter для возврата...")

    def _export_reports(self):
        ConsoleIO.show_header("Экспорт отчетов")
        
        if not self.report_service or not self.grade_repo or not self.attn_repo:
            ConsoleIO.show_warning("Сервис отчетов или репозитории недоступны.")
            input("Нажмите Enter...")
            return

        print("Выберите формат экспорта:")
        print("1. CSV (Сводка по группе)")
        print("2. TXT (Индивидуальные отчеты)")
        choice = ConsoleIO.get_input("Формат (1-2)")

        students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        
        if choice == "1":
            # CSV экспорт группового отчета
            import csv
            import os
            os.makedirs("reports", exist_ok=True)
            filename = "reports/group_summary.csv"
            
            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["ID студента", "Имя", "Средний балл", "Посещаемость %", "Статус"])
                for student in students:
                    avg = self.grade_service.get_student_average(student.id)
                    attn = self.attn_service.get_attendance_percentage(student.id)
                    status = self.analytics.get_academic_status(avg, attn)
                    status_translations = {
                        "EXCELLENT": "ОТЛИЧНО",
                        "AT RISK": "В ЗОНЕ РИСКА",
                        "CRITICAL RISK": "КРИТИЧЕСКИЙ РИСК",
                        "GOOD / STABLE": "ХОРОШО / СТАБИЛЬНО"
                    }
                    status_ru = status_translations.get(status, status)
                    writer.writerow([student.id, student.full_name, f"{avg:.2f}", f"{attn:.1f}%", status_ru])
            
            ConsoleIO.show_message(f"Сводка по группе экспортирована в: {filename}")
        
        elif choice == "2":
            # TXT экспорт для каждого студента
            exported = 0
            for student in students:
                grades = self.grade_repo.get_by_student(student.id)
                avg = self.grade_service.get_student_average(student.id)
                attn = self.attn_service.get_attendance_percentage(student.id)
                path = self.report_service.generate_student_txt_report(student, grades, avg, attn)
                exported += 1
            
            ConsoleIO.show_message(f"Экспортировано {exported} индивидуальных отчетов в директорию reports/.")
        else:
            ConsoleIO.show_error("Неверный выбор.")
        
        input("Нажмите Enter...")

    def _get_teacher_groups(self):
        """Получить группы, к которым прикреплен учитель"""
        if not self.group_repo:
            return []
        teacher_groups = []
        for group_id in self.current_user.assigned_groups:
            group = self.group_repo.get_by_id(group_id)
            if group:
                teacher_groups.append(group)
        return teacher_groups

    def _get_group_students(self, group_id):
        """Получить студентов из группы"""
        all_students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        return [s for s in all_students if s.group_id == group_id]

    def _get_group_subjects(self, group_id):
        """Получить предметы из учебного плана группы, которые ведет учитель"""
        group = self.group_repo.get_by_id(group_id) if self.group_repo else None
        if not group:
            return []
        
        # Фильтруем предметы: только те, что в плане группы И ведет учитель
        teacher_subjects = []
        for subject_id in group.curriculum_subject_ids:
            if subject_id in self.current_user.assigned_subjects:
                subject = self.subject_repo.get_by_id(subject_id) if self.subject_repo else None
                if subject:
                    teacher_subjects.append(subject)
        return teacher_subjects

    def _mark_attendance_drilldown(self):
        """Drill-down меню: Группа → Студент → Дата → Статус"""
        if not self.group_repo:
            ConsoleIO.show_error("Репозиторий групп недоступен.")
            input("Нажмите Enter...")
            return

        # Шаг 1: Выбор группы
        teacher_groups = self._get_teacher_groups()
        if not teacher_groups:
            ConsoleIO.show_warning("Вы не прикреплены ни к одной группе.")
            input("Нажмите Enter...")
            return

        ConsoleIO.show_header("Выбор группы")
        headers = ["ID: Название", "Название"]
        data = [[f"{g.id}: {g.name}", g.name] for g in teacher_groups]
        ConsoleIO.draw_table(headers, data)
        
        group_id_input = ConsoleIO.get_input("Введите ID группы")
        if not group_id_input.isdigit():
            ConsoleIO.show_error("Неверный ID группы.")
            input("Нажмите Enter...")
            return
        
        group_id = int(group_id_input)
        group = self.group_repo.get_by_id(group_id)
        if not group or group_id not in self.current_user.assigned_groups:
            ConsoleIO.show_error("Неверная группа или вы не прикреплены к этой группе.")
            input("Нажмите Enter...")
            return

        # Шаг 2: Выбор студента из группы
        students = self._get_group_students(group_id)
        if not students:
            ConsoleIO.show_warning("В этой группе нет студентов.")
            input("Нажмите Enter...")
            return

        ConsoleIO.show_header(f"Выбор студента из группы: {group.name}")
        headers = ["ID", "Имя"]
        data = [[s.id, s.full_name] for s in students]
        ConsoleIO.draw_table(headers, data)
        
        student_id_input = ConsoleIO.get_input("Введите ID студента")
        if not student_id_input.isdigit():
            ConsoleIO.show_error("Неверный ID студента.")
            input("Нажмите Enter...")
            return
        
        student_id = int(student_id_input)
        student = self.user_repo.get_by_id(student_id)
        if not student or student_id not in [s.id for s in students]:
            ConsoleIO.show_error("Неверный студент.")
            input("Нажмите Enter...")
            return

        # Шаг 3: Дата и статус
        while True:
            date = ConsoleIO.get_input("Дата (ГГГГ-ММ-ДД)")
            if Validator.is_valid_date(date):
                break
            ConsoleIO.show_error("Неверная дата! Используйте формат ГГГГ-ММ-ДД")

        while True:
            status = ConsoleIO.get_input("Статус (1 - Присутствует, 0 - Отсутствует)")
            if status in ["1", "0"]:
                break
            ConsoleIO.show_error("Пожалуйста, введите только 1 или 0.")

        status_str = "Present" if status == "1" else "Absent"
        self.mark_attn_uc.execute(student_id, date, status_str, self.current_user)
        ConsoleIO.show_message("Посещаемость отмечена!")
        input("Нажмите Enter...")

    def _add_grade_drilldown(self):
        """Drill-down меню: Группа → Студент → Предмет → Оценка"""
        if not self.group_repo or not self.subject_repo:
            ConsoleIO.show_error("Репозитории недоступны.")
            input("Нажмите Enter...")
            return

        # Шаг 1: Выбор группы
        teacher_groups = self._get_teacher_groups()
        if not teacher_groups:
            ConsoleIO.show_warning("Вы не прикреплены ни к одной группе.")
            input("Нажмите Enter...")
            return

        ConsoleIO.show_header("Выбор группы")
        headers = ["ID: Название", "Название"]
        data = [[f"{g.id}: {g.name}", g.name] for g in teacher_groups]
        ConsoleIO.draw_table(headers, data)
        
        group_id_input = ConsoleIO.get_input("Введите ID группы")
        if not group_id_input.isdigit():
            ConsoleIO.show_error("Неверный ID группы.")
            input("Нажмите Enter...")
            return
        
        group_id = int(group_id_input)
        group = self.group_repo.get_by_id(group_id)
        if not group or group_id not in self.current_user.assigned_groups:
            ConsoleIO.show_error("Неверная группа или вы не прикреплены к этой группе.")
            input("Нажмите Enter...")
            return

        # Шаг 2: Выбор предмета (из учебного плана группы, который ведет учитель)
        subjects = self._get_group_subjects(group_id)
        if not subjects:
            ConsoleIO.show_warning("Для этой группы нет доступных предметов.")
            input("Нажмите Enter...")
            return

        ConsoleIO.show_header(f"Выбор предмета для группы: {group.name}")
        headers = ["ID: Название", "Название"]
        data = [[f"{s.id}: {s.name}", s.name] for s in subjects]
        ConsoleIO.draw_table(headers, data)
        
        subject_id = ConsoleIO.get_input("Введите ID предмета")
        subject = self.subject_repo.get_by_id(subject_id)
        
        # Валидация тройного пересечения
        is_valid, message = Validator.validate_triple_intersection(
            self.current_user, group_id, int(subject_id) if subject_id.isdigit() else -1, self.group_repo
        )
        if not is_valid:
            message_translations = {
                "Teacher is not assigned to this group": "Учитель не прикреплен к этой группе",
                "Teacher does not teach this subject": "Учитель не ведет этот предмет",
                "Subject is not in group's curriculum": "Предмет не входит в учебный план группы",
                "Group not found": "Группа не найдена"
            }
            message_ru = message_translations.get(message, message)
            ConsoleIO.show_error(f"Ошибка валидации: {message_ru}")
            input("Нажмите Enter...")
            return

        # Шаг 3: Выбор студента
        students = self._get_group_students(group_id)
        if not students:
            ConsoleIO.show_warning("В этой группе нет студентов.")
            input("Нажмите Enter...")
            return

        ConsoleIO.show_header(f"Выбор студента из группы: {group.name}")
        headers = ["ID", "Имя"]
        data = [[s.id, s.full_name] for s in students]
        ConsoleIO.draw_table(headers, data)
        
        student_id = ConsoleIO.get_input("Введите ID студента")
        if not Validator.student_exists(student_id, self.user_repo):
            ConsoleIO.show_error("Неверный студент.")
            input("Нажмите Enter...")
            return

        # Шаг 4: Оценка
        while True:
            grade = ConsoleIO.get_input("Оценка (0-100)")
            if Validator.is_valid_score(grade):
                break
            ConsoleIO.show_error("Неверная оценка! Должно быть число от 0 до 100.")

        self.add_grade_uc.execute(student_id, subject.name, grade, self.current_user)
        ConsoleIO.show_message("Оценка добавлена!")
        input("Нажмите Enter...")

    @log_action(action_description="Массовая отметка посещаемости группы")
    def _bulk_mark_attendance(self):
        """Bulk Action: Отметить всех студентов группы как Present"""
        if not self.group_repo:
            ConsoleIO.show_error("Репозиторий групп недоступен.")
            input("Нажмите Enter...")
            return

        teacher_groups = self._get_teacher_groups()
        if not teacher_groups:
            ConsoleIO.show_warning("Вы не прикреплены ни к одной группе.")
            input("Нажмите Enter...")
            return

        ConsoleIO.show_header("Массовая отметка посещаемости - Все присутствуют")
        headers = ["ID: Название", "Название"]
        data = [[f"{g.id}: {g.name}", g.name] for g in teacher_groups]
        ConsoleIO.draw_table(headers, data)
        
        group_id_input = ConsoleIO.get_input("Введите ID группы")
        if not group_id_input.isdigit():
            ConsoleIO.show_error("Неверный ID группы.")
            input("Нажмите Enter...")
            return
        
        group_id = int(group_id_input)
        group = self.group_repo.get_by_id(group_id)
        if not group or group_id not in self.current_user.assigned_groups:
            ConsoleIO.show_error("Неверная группа.")
            input("Нажмите Enter...")
            return

        students = self._get_group_students(group_id)
        if not students:
            ConsoleIO.show_warning("В этой группе нет студентов.")
            input("Нажмите Enter...")
            return

        if not ConsoleIO.confirm_action(f"Отметить всех {len(students)} студентов как Присутствующие?"):
            return

        # Валидация даты
        while True:
            date = ConsoleIO.get_input("Дата (ГГГГ-ММ-ДД)")
            if Validator.is_valid_date(date):
                break
            ConsoleIO.show_error("Неверная дата! Используйте формат ГГГГ-ММ-ДД")

        # Отмечаем всех
        marked = 0
        for student in students:
            self.mark_attn_uc.execute(student.id, date, "Present", self.current_user)
            marked += 1

        ConsoleIO.show_message(f"Отмечено {marked} студентов как Присутствующие.")
        input("Нажмите Enter...")

    def _trend_analysis(self):
        """Trend Analysis: Сравнение последних оценок со средними"""
        ConsoleIO.show_header("Анализ трендов")
        
        if not self.grade_repo:
            ConsoleIO.show_warning("Репозиторий оценок недоступен.")
            input("Нажмите Enter...")
            return

        students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        if not students:
            ConsoleIO.show_warning("Студенты не найдены.")
            input("Нажмите Enter...")
            return

        table_data = []
        trend_translations = {"up": "Рост", "down": "Спад", "stable": "Стабильно"}
        for student in students:
            grades = self.grade_repo.get_by_student(student.id)
            if len(grades) >= 3:
                recent_avg, trend = self.analytics.analyze_trend(grades, num_recent=3)
                if trend:
                    trend_icon = ConsoleIO.draw_trend(recent_avg - 10, recent_avg) if recent_avg else "↔️"
                    trend_ru = trend_translations.get(trend, trend)
                    table_data.append([
                        student.id,
                        student.full_name,
                        f"{recent_avg:.2f}" if recent_avg else "Н/Д",
                        trend_icon,
                        trend_ru
                    ])

        if table_data:
            headers = ["ID", "Студент", "Среднее (последние)", "Тренд", "Направление"]
            ConsoleIO.draw_table(headers, table_data)
        else:
            ConsoleIO.show_warning("Недостаточно данных для анализа трендов (нужно минимум 3 оценки на студента).")
        
        input("\nНажмите Enter...")

    def _top_bottom_students(self):
        """Показывает топ и отстающих студентов"""
        ConsoleIO.show_header("Топ / Отстающие студенты")
        
        if not self.grade_repo:
            ConsoleIO.show_warning("Репозиторий оценок недоступен.")
            input("Нажмите Enter...")
            return

        students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        if not students:
            ConsoleIO.show_warning("Студенты не найдены.")
            input("Нажмите Enter...")
            return

        # Собираем данные
        students_data = []
        for student in students:
            avg = self.grade_service.get_student_average(student.id)
            students_data.append({
                'id': student.id,
                'name': student.full_name,
                'avg_grade': avg
            })

        top_students = self.analytics.get_top_students(students_data, top_n=5)
        bottom_students = self.analytics.get_bottom_students(students_data, bottom_n=5)

        print("\n🏆 ТОП-5 СТУДЕНТОВ:")
        headers = ["ID", "Имя", "Средний балл"]
        data = [[s['id'], s['name'], f"{s['avg_grade']:.2f}"] for s in top_students]
        ConsoleIO.draw_table(headers, data)

        print("\n⚠️ ОТСТАЮЩИЕ 5 СТУДЕНТОВ:")
        data = [[s['id'], s['name'], f"{s['avg_grade']:.2f}"] for s in bottom_students]
        ConsoleIO.draw_table(headers, data)
        
        input("\nНажмите Enter...")

    def _search_students(self):
        """Поиск студентов по подстроке"""
        ConsoleIO.show_header("Поиск студентов")
        
        query = ConsoleIO.get_input("Введите запрос для поиска (имя или имя пользователя)")
        if not query:
            return

        results = Validator.search_students(query, self.user_repo)
        if results:
            headers = ["ID", "Имя", "Имя пользователя", "Группа"]
            data = []
            for s in results:
                group_name = "Н/Д"
                if s.group_id and self.group_repo:
                    group = self.group_repo.get_by_id(s.group_id)
                    if group:
                        group_name = f"{s.group_id}: {group.name}"
                data.append([s.id, s.full_name, s.username, group_name])
            ConsoleIO.draw_table(headers, data)
        else:
            ConsoleIO.show_warning("Студенты, соответствующие вашему запросу, не найдены.")
        
        input("\nНажмите Enter...")
