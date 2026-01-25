from ui.console_io import ConsoleIO
from common.decorators.require_role import require_role
from services.analytics_service import AnalyticsService


class StudentController:
    def __init__(self, grade_repo, attn_repo, grade_service, attn_service, report_service):
        self.grade_repo = grade_repo
        self.attn_repo = attn_repo
        self.grade_service = grade_service
        self.attn_service = attn_service
        self.report_service = report_service
        self.analytics = AnalyticsService()
        self.current_user = None

    @require_role(["Student"])
    def run_student_menu(self, user):
        self.current_user = user
        while True:
            ConsoleIO.clear_screen()
            ConsoleIO.show_header(f"║ ПОРТАЛ СТУДЕНТА - {user.full_name} ║")
            print("1. Мои оценки")
            print("2. Моя посещаемость")
            print("3. Сводка прогресса")
            print("4. Скачать отчет о прогрессе (TXT)")
            print("0. Вернуться в главное меню")

            choice = ConsoleIO.get_input("Выберите опцию")

            if choice == "1":
                self._show_grades()
            elif choice == "2":
                self._show_attendance()
            elif choice == "3":
                self._progress_summary()
            elif choice == "4":
                self._download_report()
            elif choice == "0":
                break

    def _show_grades(self):
        ConsoleIO.show_header("Мои оценки")
        
        # Получаем оценки текущего студента
        grades = self.grade_repo.get_by_student(self.current_user.id)
        avg = self.grade_service.get_student_average(self.current_user.id)

        if not grades:
            ConsoleIO.show_warning("Оценки еще не записаны.")
        else:
            headers = ["Предмет", "Оценка", "Дата"]
            data = [[g.subject, g.grade, g.date] for g in grades]
            ConsoleIO.draw_table(headers, data)

        print(f"\n{'ОБЩИЙ СРЕДНИЙ БАЛЛ':<20}: {avg:.2f}")
        input("\nНажмите Enter для возврата...")

    def _show_attendance(self):
        ConsoleIO.show_header("Моя посещаемость")
        
        records = self.attn_repo.get_by_student(self.current_user.id)
        pct = self.attn_service.get_attendance_percentage(self.current_user.id)
        
        if records:
            headers = ["Дата", "Статус"]
            status_translations = {"Present": "Присутствует", "Absent": "Отсутствует"}
            data = [[r.date, status_translations.get(r.status, r.status)] for r in records]
            ConsoleIO.draw_table(headers, data)
        else:
            ConsoleIO.show_warning("Записи о посещаемости не найдены.")
        
        print(f"\n{'Процент посещаемости':<20}: {pct:.1f}%")
        if pct < 80:
            ConsoleIO.show_warning("Ваша посещаемость ниже 80%!")
        
        input("\nНажмите Enter для возврата...")

    def _progress_summary(self):
        ConsoleIO.show_header("Сводка прогресса")
        
        grades = self.grade_repo.get_by_student(self.current_user.id)
        avg_grade = self.grade_service.get_student_average(self.current_user.id)
        attn_pct = self.attn_service.get_attendance_percentage(self.current_user.id)
        status = self.analytics.get_academic_status(avg_grade, attn_pct)
        
        # Progress bar для среднего балла
        grade_bar = self.analytics.generate_progress_bar(avg_grade, length=20)
        attn_bar = self.analytics.generate_progress_bar(attn_pct, length=20)
        
        status_translations = {
            "EXCELLENT": "ОТЛИЧНО",
            "AT RISK": "В ЗОНЕ РИСКА",
            "CRITICAL RISK": "КРИТИЧЕСКИЙ РИСК",
            "GOOD / STABLE": "ХОРОШО / СТАБИЛЬНО"
        }
        status_ru = status_translations.get(status, status)
        
        print(f"\n{'Метрика':<25} | {'Значение':<30}")
        print("-" * 60)
        print(f"{'Средний балл':<25} | {grade_bar:<30}")
        print(f"{'Процент посещаемости':<25} | {attn_bar:<30}")
        print(f"{'Академический статус':<25} | {status_ru:<30}")
        
        # Визуальный индикатор статуса
        if status == "EXCELLENT":
            ConsoleIO.show_status("Отличная успеваемость! Продолжайте в том же духе!", "ok")
        elif "RISK" in status:
            ConsoleIO.show_warning(f"Статус: {status_ru} - Пожалуйста, улучшите свою успеваемость.")
        else:
            ConsoleIO.show_status(f"Статус: {status_ru} - Хороший прогресс.", "info")
        
        input("\nНажмите Enter для возврата...")

    def _download_report(self):
        ConsoleIO.show_header("Скачать отчет о прогрессе")
        
        grades = self.grade_repo.get_by_student(self.current_user.id)
        avg = self.grade_service.get_student_average(self.current_user.id)
        attn = self.attn_service.get_attendance_percentage(self.current_user.id)

        path = self.report_service.generate_student_txt_report(
            self.current_user, grades, avg, attn
        )
        ConsoleIO.show_message(f"Отчет успешно создан: {path}")
        input("Нажмите Enter...")