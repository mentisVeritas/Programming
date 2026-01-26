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
            ConsoleIO.show_header(f"║ TALABA PORTALI - {user.full_name} ║")
            print("1. Mening baholarim")
            print("2. Mening davomatim")
            print("3. Progress xulosasi")
            print("4. Progress hisobotini yuklab olish (TXT)")
            print("0. Asosiy menyuga qaytish")

            choice = ConsoleIO.get_input("Variantni tanlang")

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
        ConsoleIO.show_header("Mening baholarim")
        
        # Joriy talabaning baholarini olamiz
        grades = self.grade_repo.get_by_student(self.current_user.id)
        avg = self.grade_service.get_student_average(self.current_user.id)

        if not grades:
            ConsoleIO.show_warning("Baholar hali yozilmagan.")
        else:
            headers = ["Fan", "Baho", "Sana"]
            data = [[g.subject, g.grade, g.date] for g in grades]
            ConsoleIO.draw_table(headers, data)

        ortacha_baho = "UMUMIY O'RTACHA BAHO"
        print(f"\n{ortacha_baho:<20}: {avg:.2f}")
        input("\nQaytish uchun Enter tugmasini bosing...")

    def _show_attendance(self):
        ConsoleIO.show_header("Mening davomatim")
        
        records = self.attn_repo.get_by_student(self.current_user.id)
        pct = self.attn_service.get_attendance_percentage(self.current_user.id)
        
        if records:
            headers = ["Sana", "Status"]
            status_translations = {"Present": "Qatnashdi", "Absent": "Qatnashmadi"}
            data = [[r.date, status_translations.get(r.status, r.status)] for r in records]
            ConsoleIO.draw_table(headers, data)
        else:
            ConsoleIO.show_warning("Davomat yozuvlari topilmadi.")
        
        print(f"\n{'Davomat foizi':<20}: {pct:.1f}%")
        if pct < 80:
            ConsoleIO.show_warning("Sizning davomatingiz 80% dan past!")
        
        input("\nQaytish uchun Enter tugmasini bosing...")

    def _progress_summary(self):
        ConsoleIO.show_header("Progress xulosasi")
        
        grades = self.grade_repo.get_by_student(self.current_user.id)
        avg_grade = self.grade_service.get_student_average(self.current_user.id)
        attn_pct = self.attn_service.get_attendance_percentage(self.current_user.id)
        status = self.analytics.get_academic_status(avg_grade, attn_pct)
        
        # O'rtacha baho uchun progress bar
        grade_bar = self.analytics.generate_progress_bar(avg_grade, length=20)
        attn_bar = self.analytics.generate_progress_bar(attn_pct, length=20)
        
        status_translations = {
            "EXCELLENT": "A'LO",
            "AT RISK": "XAVF ZONASIDA",
            "CRITICAL RISK": "KRITIK XAVF",
            "GOOD / STABLE": "YAXSHI / BARQAROR"
        }
        status_uz = status_translations.get(status, status)
        
        print(f"\n{'Metrika':<25} | {'Qiymat':<30}")
        print("-" * 60)
        ortacha_baho = "O'rtacha baho"
        print(f"{ortacha_baho:<25} | {grade_bar:<30}")
        print(f"{'Davomat foizi':<25} | {attn_bar:<30}")
        print(f"{'Akademik status':<25} | {status_uz:<30}")
        
        # Status ko'rsatkichi
        if status == "EXCELLENT":
            ConsoleIO.show_status("A'lo o'qish! Shu tarzda davom eting!", "ok")
        elif "RISK" in status:
            ConsoleIO.show_warning(f"Status: {status_uz} - Iltimos, o'qishingizni yaxshilang.")
        else:
            ConsoleIO.show_status(f"Status: {status_uz} - Yaxshi progress.", "info")
        
        input("\nQaytish uchun Enter tugmasini bosing...")

    def _download_report(self):
        ConsoleIO.show_header("Progress hisobotini yuklab olish")
        
        grades = self.grade_repo.get_by_student(self.current_user.id)
        avg = self.grade_service.get_student_average(self.current_user.id)
        attn = self.attn_service.get_attendance_percentage(self.current_user.id)

        path = self.report_service.generate_student_txt_report(
            self.current_user, grades, avg, attn
        )
        ConsoleIO.show_message(f"Hisobot muvaffaqiyatli yaratildi: {path}")
        input("Enter tugmasini bosing...")