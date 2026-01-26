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
            ConsoleIO.show_header(f"║ O'QITUVCHI ISH MAYDONI - {user.full_name} ║")
            print("1. Davomatni belgilash (Qadam-baqadam)")
            print("2. Baho qo'shish (Qadam-baqadam)")
            print("3. Ommaviy davomat belgilash")
            print("4. Guruh analitikasi")
            print("5. Trend tahlili")
            print("6. Eng yaxshi/Orqada qolgan talabalar")
            print("7. Talabalarni qidirish")
            print("8. Hisobotlarni eksport qilish")
            print("0. Asosiy menyuga qaytish")

            choice = ConsoleIO.get_input("Variantni tanlang")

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
        print("\n--- Talabalar ro'yxati ---")
        for s in students:
            group_info = ""
            if s.group_id and self.group_repo:
                group = self.group_repo.get_by_id(s.group_id)
                if group:
                    group_info = f" | Guruh: {group.name}"
            print(f"ID: {s.id} | Ism: {s.full_name}{group_info}")

        while True:
            sid = ConsoleIO.get_input("Talaba ID kiriting (yoki bekor qilish uchun '0')")
            if sid == "0":
                return None

            # Talaba mavjudligini tekshiramiz
            student = self.user_repo.get_by_id(sid)
            if student and student.role == "Student":
                return sid
            else:
                ConsoleIO.show_error(f"ID {sid} bo'lgan talaba topilmadi. Qayta urinib ko'ring.")

    @log_action(action_description="Talaba davomatini belgilash")
    def _mark_attendance(self):
        student_id = self._get_student_selection()
        if not student_id:
            return

        # Talaba mavjudligini tekshirish
        if not Validator.student_exists(student_id, self.user_repo):
            ConsoleIO.show_error(f"ID {student_id} bo'lgan talaba mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        # Sana validatsiyasi
        while True:
            date = ConsoleIO.get_input("Sana (YYYY-MM-DD)")
            if Validator.is_valid_date(date):
                break
            ConsoleIO.show_error("Noto'g'ri sana! YYYY-MM-DD formatini ishlating (masalan, 2024-05-20) va sana mavjudligiga ishonch hosil qiling.")

        # Status validatsiyasi
        while True:
            status = ConsoleIO.get_input("Status (1 - Qatnashdi, 0 - Qatnashmadi)")
            if status in ["1", "0"]:
                break
            ConsoleIO.show_error("Iltimos, faqat 1 yoki 0 kiriting.")

        status_str = "Present" if status == "1" else "Absent"

        self.mark_attn_uc.execute(student_id, date, status_str, self.current_user)
        ConsoleIO.show_message("Davomat belgilandi!")
        input("Enter tugmasini bosing...")

    @log_action(action_description="Talabaga baho qo'shish")
    def _add_grade(self):
        student_id = self._get_student_selection()
        if not student_id:
            return

        # Talaba mavjudligini tekshirish
        if not Validator.student_exists(student_id, self.user_repo):
            ConsoleIO.show_error(f"ID {student_id} bo'lgan talaba mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        subject = ConsoleIO.get_input("Fan")

        # Baho validatsiyasi
        while True:
            grade = ConsoleIO.get_input("Baho (0-100)")
            if Validator.is_valid_score(grade):
                break
            ConsoleIO.show_error("Noto'g'ri baho! 0 dan 100 gacha bo'lgan raqam bo'lishi kerak.")

        self.add_grade_uc.execute(student_id, subject, grade, self.current_user)
        ConsoleIO.show_message("Baho qo'shildi!")
        input("Enter tugmasini bosing...")

    def _group_analytics(self):
        ConsoleIO.show_header("Guruh analitikasi paneli")
        
        if not self.grade_repo or not self.attn_repo:
            ConsoleIO.show_warning("Analitika uchun repozitoriyalar mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        if not self.current_user:
            ConsoleIO.show_warning("Foydalanuvchi aniqlanmagan.")
            input("Enter tugmasini bosing...")
            return

        # O'qituvchi fanlarini olamiz
        teacher_subjects = []
        if hasattr(self.current_user, 'assigned_subjects') and self.current_user.assigned_subjects:
            if self.subject_repo:
                for subj_id in self.current_user.assigned_subjects:
                    subject = self.subject_repo.get_by_id(subj_id)
                    if subject:
                        teacher_subjects.append(subject.name)
        
        if not teacher_subjects:
            ConsoleIO.show_warning("Sizga tayinlangan fanlar yo'q.")
            input("Enter tugmasini bosing...")
            return

        # O'qituvchi guruhlarini olamiz
        teacher_groups = []
        if hasattr(self.current_user, 'assigned_groups') and self.current_user.assigned_groups:
            teacher_groups = self.current_user.assigned_groups

        # Talabalarni filtrlash: faqat o'qituvchi guruhlaridan
        all_students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        if teacher_groups:
            students = [s for s in all_students if s.group_id in teacher_groups]
        else:
            students = all_students
        
        if not students:
            ConsoleIO.show_warning("Sizning guruhlaringizda talabalar topilmadi.")
            input("Enter tugmasini bosing...")
            return

        # Har bir talaba uchun ma'lumotlarni yig'amiz
        table_data = []
        status_translations = {
            "EXCELLENT": "A'LO",
            "AT RISK": "XAVF ZONASIDA",
            "CRITICAL RISK": "KRITIK XAVF",
            "GOOD / STABLE": "YAXSHI / BARQAROR"
        }
        
        teacher_id = self.current_user.id
        
        for student in students:
            # Baholarni faqat o'qituvchi fanlari bo'yicha filtrlash
            all_grades = self.grade_repo.get_by_student(student.id)
            filtered_grades = [g for g in all_grades if g.subject in teacher_subjects]
            
            if filtered_grades:
                avg_grade = sum(float(g.grade) for g in filtered_grades) / len(filtered_grades)
            else:
                avg_grade = 0.0
            
            # Davomatni faqat shu o'qituvchi yozuvlari bo'yicha filtrlash
            all_attendance = self.attn_repo.get_by_student(student.id)
            filtered_attendance = [a for a in all_attendance if a.teacher_id == teacher_id]
            
            if filtered_attendance:
                present = sum(1 for r in filtered_attendance if r.status == "Present")
                attn_pct = (present / len(filtered_attendance)) * 100
            else:
                attn_pct = 0.0
            
            status = self.analytics.get_academic_status(avg_grade, attn_pct)
            status_uz = status_translations.get(status, status)
            
            # Xavf ko'rsatkichini aniqlaymiz
            risk_indicator = "✅" if status == "EXCELLENT" else ("⚠️" if "RISK" in status else "•")
            
            table_data.append([
                student.id,
                student.full_name,
                f"{avg_grade:.2f}",
                f"{attn_pct:.1f}%",
                status_uz,
                risk_indicator
            ])

        headers = ["ID", "Talaba ismi", "O'rtacha baho", "Davomat %", "Status", "Xavf"]
        ConsoleIO.draw_table(headers, table_data)
        input("\nQaytish uchun Enter tugmasini bosing...")

    def _export_reports(self):
        ConsoleIO.show_header("Hisobotlarni eksport qilish")
        
        if not self.report_service or not self.grade_repo or not self.attn_repo:
            ConsoleIO.show_warning("Hisobotlar xizmati yoki repozitoriyalar mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        print("Eksport formatini tanlang:")
        print("1. CSV (Guruh bo'yicha xulosa)")
        print("2. TXT (Individual hisobotlar)")
        choice = ConsoleIO.get_input("Format (1-2)")

        students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        
        if choice == "1":
            # CSV guruh hisobotini eksport qilish
            import csv
            import os
            os.makedirs("reports", exist_ok=True)
            filename = "reports/group_summary.csv"
            
            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Talaba ID", "Ism", "O'rtacha baho", "Davomat %", "Status"])
                for student in students:
                    avg = self.grade_service.get_student_average(student.id)
                    attn = self.attn_service.get_attendance_percentage(student.id)
                    status = self.analytics.get_academic_status(avg, attn)
                    status_translations = {
                        "EXCELLENT": "A'LO",
                        "AT RISK": "XAVF ZONASIDA",
                        "CRITICAL RISK": "KRITIK XAVF",
                        "GOOD / STABLE": "YAXSHI / BARQAROR"
                    }
                    status_uz = status_translations.get(status, status)
                    writer.writerow([student.id, student.full_name, f"{avg:.2f}", f"{attn:.1f}%", status_uz])
            
            ConsoleIO.show_message(f"Guruh bo'yicha xulosa eksport qilindi: {filename}")
        
        elif choice == "2":
            # Har bir talaba uchun TXT eksport
            exported = 0
            for student in students:
                grades = self.grade_repo.get_by_student(student.id)
                avg = self.grade_service.get_student_average(student.id)
                attn = self.attn_service.get_attendance_percentage(student.id)
                path = self.report_service.generate_student_txt_report(student, grades, avg, attn)
                exported += 1
            
            ConsoleIO.show_message(f"{exported} ta individual hisobot reports/ papkasiga eksport qilindi.")
        else:
            ConsoleIO.show_error("Noto'g'ri tanlov.")
        
        input("Enter tugmasini bosing...")

    def _get_teacher_groups(self):
        """O'qituvchiga biriktirilgan guruhlarni olish"""
        if not self.group_repo:
            return []
        teacher_groups = []
        for group_id in self.current_user.assigned_groups:
            group = self.group_repo.get_by_id(group_id)
            if group:
                teacher_groups.append(group)
        return teacher_groups

    def _get_group_students(self, group_id):
        """Guruhdan talabalarni olish"""
        all_students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        return [s for s in all_students if s.group_id == group_id]

    def _get_group_subjects(self, group_id):
        """Guruhning o'quv rejasidagi fanlarni olish, ularni o'qituvchi o'qitadi"""
        group = self.group_repo.get_by_id(group_id) if self.group_repo else None
        if not group:
            return []
        
        # Fanlarni filtrlash: faqat guruh rejasidagi VA o'qituvchi o'qitadigan
        teacher_subjects = []
        for subject_id in group.curriculum_subject_ids:
            if subject_id in self.current_user.assigned_subjects:
                subject = self.subject_repo.get_by_id(subject_id) if self.subject_repo else None
                if subject:
                    teacher_subjects.append(subject)
        return teacher_subjects

    def _mark_attendance_drilldown(self):
        """Qadam-baqadam menyu: Guruh → Talaba → Sana → Status"""
        if not self.group_repo:
            ConsoleIO.show_error("Guruhlar repozitoriyasi mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        # Qadam 1: Guruhni tanlash
        teacher_groups = self._get_teacher_groups()
        if not teacher_groups:
            ConsoleIO.show_warning("Siz hech qanday guruhga biriktirilmagansiz.")
            input("Enter tugmasini bosing...")
            return

        ConsoleIO.show_header("Guruhni tanlash")
        headers = ["ID", "Nomi"]
        data = [[g.id, g.name] for g in teacher_groups]
        ConsoleIO.draw_table(headers, data)
        
        group_id_input = ConsoleIO.get_input("Guruh ID kiriting")
        if not group_id_input.isdigit():
            ConsoleIO.show_error("Noto'g'ri guruh ID.")
            input("Enter tugmasini bosing...")
            return
        
        group_id = int(group_id_input)
        group = self.group_repo.get_by_id(group_id)
        if not group or group_id not in self.current_user.assigned_groups:
            ConsoleIO.show_error("Noto'g'ri guruh yoki siz bu guruhga biriktirilmagansiz.")
            input("Enter tugmasini bosing...")
            return

        # Qadam 2: Guruhdan talabani tanlash
        students = self._get_group_students(group_id)
        if not students:
            ConsoleIO.show_warning("Bu guruhda talabalar yo'q.")
            input("Enter tugmasini bosing...")
            return

        ConsoleIO.show_header(f"Guruhdan talabani tanlash: {group.name}")
        headers = ["ID", "Ism"]
        data = [[s.id, s.full_name] for s in students]
        ConsoleIO.draw_table(headers, data)
        
        student_id_input = ConsoleIO.get_input("Talaba ID kiriting")
        if not student_id_input.isdigit():
            ConsoleIO.show_error("Noto'g'ri talaba ID.")
            input("Enter tugmasini bosing...")
            return
        
        student_id = int(student_id_input)
        student = self.user_repo.get_by_id(student_id)
        if not student or student_id not in [s.id for s in students]:
            ConsoleIO.show_error("Noto'g'ri talaba.")
            input("Enter tugmasini bosing...")
            return

        # Qadam 3: Sana va status
        while True:
            date = ConsoleIO.get_input("Sana (YYYY-MM-DD)")
            if Validator.is_valid_date(date):
                break
            ConsoleIO.show_error("Noto'g'ri sana! YYYY-MM-DD formatini ishlating")

        while True:
            status = ConsoleIO.get_input("Status (1 - Qatnashdi, 0 - Qatnashmadi)")
            if status in ["1", "0"]:
                break
            ConsoleIO.show_error("Iltimos, faqat 1 yoki 0 kiriting.")

        status_str = "Present" if status == "1" else "Absent"
        self.mark_attn_uc.execute(student_id, date, status_str, self.current_user)
        ConsoleIO.show_message("Davomat belgilandi!")
        input("Enter tugmasini bosing...")

    def _add_grade_drilldown(self):
        """Qadam-baqadam menyu: Guruh → Talaba → Fan → Baho"""
        if not self.group_repo or not self.subject_repo:
            ConsoleIO.show_error("Repozitoriyalar mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        # Qadam 1: Guruhni tanlash
        teacher_groups = self._get_teacher_groups()
        if not teacher_groups:
            ConsoleIO.show_warning("Siz hech qanday guruhga biriktirilmagansiz.")
            input("Enter tugmasini bosing...")
            return

        ConsoleIO.show_header("Guruhni tanlash")
        headers = ["ID", "Nomi"]
        data = [[g.id, g.name] for g in teacher_groups]
        ConsoleIO.draw_table(headers, data)
        
        group_id_input = ConsoleIO.get_input("Guruh ID kiriting")
        if not group_id_input.isdigit():
            ConsoleIO.show_error("Noto'g'ri guruh ID.")
            input("Enter tugmasini bosing...")
            return

        group_id = int(group_id_input)
        group = self.group_repo.get_by_id(group_id)
        if not group or group_id not in self.current_user.assigned_groups:
            ConsoleIO.show_error("Noto'g'ri guruh yoki siz bu guruhga biriktirilmagansiz.")
            input("Enter tugmasini bosing...")
            return

        # Qadam 2: Fanni tanlash (guruhning o'quv rejasidan, o'qituvchi o'qitadigan)
        subjects = self._get_group_subjects(group_id)
        if not subjects:
            ConsoleIO.show_warning("Bu guruh uchun mavjud fanlar yo'q.")
            input("Enter tugmasini bosing...")
            return

        ConsoleIO.show_header(f"Guruh uchun fanni tanlash: {group.name}")
        headers = ["ID", "Nomi"]
        data = [[s.id, s.name] for s in subjects]
        ConsoleIO.draw_table(headers, data)
        
        subject_id = ConsoleIO.get_input("Fan ID kiriting")
        subject = self.subject_repo.get_by_id(subject_id)
        
        # Uch tomonlama kesishish validatsiyasi
        is_valid, message = Validator.validate_triple_intersection(
            self.current_user, group_id, int(subject_id) if subject_id.isdigit() else -1, self.group_repo
        )
        if not is_valid:
            message_translations = {
                "Teacher is not assigned to this group": "O'qituvchi bu guruhga biriktirilmagan",
                "Teacher does not teach this subject": "O'qituvchi bu fanni o'qitmaydi",
                "Subject is not in group's curriculum": "Fan guruhning o'quv rejasiga kirmaydi",
                "Group not found": "Guruh topilmadi"
            }
            message_uz = message_translations.get(message, message)
            ConsoleIO.show_error(f"Validatsiya xatosi: {message_uz}")
            input("Enter tugmasini bosing...")
            return

        # Qadam 3: Talabani tanlash
        students = self._get_group_students(group_id)
        if not students:
            ConsoleIO.show_warning("Bu guruhda talabalar yo'q.")
            input("Enter tugmasini bosing...")
            return

        ConsoleIO.show_header(f"Guruhdan talabani tanlash: {group.name}")
        headers = ["ID", "Ism"]
        data = [[s.id, s.full_name] for s in students]
        ConsoleIO.draw_table(headers, data)
        
        student_id = ConsoleIO.get_input("Talaba ID kiriting")
        if not Validator.student_exists(student_id, self.user_repo):
            ConsoleIO.show_error("Noto'g'ri talaba.")
            input("Enter tugmasini bosing...")
            return

        # Qadam 4: Baho
        while True:
            grade = ConsoleIO.get_input("Baho (0-100)")
            if Validator.is_valid_score(grade):
                break
            ConsoleIO.show_error("Noto'g'ri baho! 0 dan 100 gacha bo'lgan raqam bo'lishi kerak.")

        self.add_grade_uc.execute(student_id, subject.name, grade, self.current_user)
        ConsoleIO.show_message("Baho qo'shildi!")
        input("Enter tugmasini bosing...")

    @log_action(action_description="Guruh davomatini ommaviy belgilash")
    def _bulk_mark_attendance(self):
        """Ommaviy harakat: Guruhning barcha talabalarini Qatnashdi sifatida belgilash"""
        if not self.group_repo:
            ConsoleIO.show_error("Guruhlar repozitoriyasi mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        teacher_groups = self._get_teacher_groups()
        if not teacher_groups:
            ConsoleIO.show_warning("Siz hech qanday guruhga biriktirilmagansiz.")
            input("Enter tugmasini bosing...")
            return

        ConsoleIO.show_header("Ommaviy davomat belgilash - Hammasi qatnashdi")
        headers = ["ID", "Nomi"]
        data = [[g.id, g.name] for g in teacher_groups]
        ConsoleIO.draw_table(headers, data)
        
        group_id_input = ConsoleIO.get_input("Guruh ID kiriting")
        if not group_id_input.isdigit():
            ConsoleIO.show_error("Noto'g'ri guruh ID.")
            input("Enter tugmasini bosing...")
            return

        group_id = int(group_id_input)
        group = self.group_repo.get_by_id(group_id)
        if not group or group_id not in self.current_user.assigned_groups:
            ConsoleIO.show_error("Noto'g'ri guruh.")
            input("Enter tugmasini bosing...")
            return

        students = self._get_group_students(group_id)
        if not students:
            ConsoleIO.show_warning("Bu guruhda talabalar yo'q.")
            input("Enter tugmasini bosing...")
            return

        if not ConsoleIO.confirm_action(f"Barcha {len(students)} ta talabani Qatnashdi sifatida belgilash?"):
            return

        # Sana validatsiyasi
        while True:
            date = ConsoleIO.get_input("Sana (YYYY-MM-DD)")
            if Validator.is_valid_date(date):
                break
            ConsoleIO.show_error("Noto'g'ri sana! YYYY-MM-DD formatini ishlating")

        # Hammasini belgilaymiz
        marked = 0
        for student in students:
            self.mark_attn_uc.execute(student.id, date, "Present", self.current_user)
            marked += 1

        ConsoleIO.show_message(f"{marked} ta talaba Qatnashdi sifatida belgilandi.")
        input("Enter tugmasini bosing...")

    def _trend_analysis(self):
        """Trend tahlili: Oxirgi baholarni o'rtachalar bilan solishtirish"""
        ConsoleIO.show_header("Trend tahlili")
        
        if not self.grade_repo:
            ConsoleIO.show_warning("Baholar repozitoriyasi mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        if not students:
            ConsoleIO.show_warning("Talabalar topilmadi.")
            input("Enter tugmasini bosing...")
            return

        table_data = []
        trend_translations = {"up": "O'sish", "down": "Pasayish", "stable": "Barqaror"}
        for student in students:
            grades = self.grade_repo.get_by_student(student.id)
            if len(grades) >= 3:
                recent_avg, trend = self.analytics.analyze_trend(grades, num_recent=3)
                if trend:
                    trend_icon = ConsoleIO.draw_trend(recent_avg - 10, recent_avg) if recent_avg else "↔️"
                    trend_uz = trend_translations.get(trend, trend)
                    table_data.append([
                        student.id,
                        student.full_name,
                        f"{recent_avg:.2f}" if recent_avg else "N/D",
                        trend_icon,
                        trend_uz
                    ])

        if table_data:
            headers = ["ID", "Talaba", "O'rtacha (oxirgi)", "Trend", "Yo'nalish"]
            ConsoleIO.draw_table(headers, table_data)
        else:
            ConsoleIO.show_warning("Trend tahlili uchun ma'lumotlar yetarli emas (har bir talaba uchun kamida 3 ta baho kerak).")
        
        input("\nEnter tugmasini bosing...")

    def _top_bottom_students(self):
        """Eng yaxshi va orqada qolgan talabalarni ko'rsatadi"""
        ConsoleIO.show_header("Eng yaxshi / Orqada qolgan talabalar")
        
        if not self.grade_repo:
            ConsoleIO.show_warning("Baholar repozitoriyasi mavjud emas.")
            input("Enter tugmasini bosing...")
            return

        students = [u for u in self.user_repo.get_all() if u.role == "Student"]
        if not students:
            ConsoleIO.show_warning("Talabalar topilmadi.")
            input("Enter tugmasini bosing...")
            return

        # Ma'lumotlarni yig'amiz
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

        print("\n🏆 TOP-5 TALABALAR:")
        headers = ["ID", "Ism", "O'rtacha baho"]
        data = [[s['id'], s['name'], f"{s['avg_grade']:.2f}"] for s in top_students]
        ConsoleIO.draw_table(headers, data)

        print("\n⚠️ ORQADA QOLGAN 5 TALABA:")
        data = [[s['id'], s['name'], f"{s['avg_grade']:.2f}"] for s in bottom_students]
        ConsoleIO.draw_table(headers, data)
        
        input("\nEnter tugmasini bosing...")

    def _search_students(self):
        """Talabalarni qismiy qator bo'yicha qidirish"""
        ConsoleIO.show_header("Talabalarni qidirish")
        
        query = ConsoleIO.get_input("Qidiruv so'rovini kiriting (ism yoki foydalanuvchi nomi)")
        if not query:
            return

        results = Validator.search_students(query, self.user_repo)
        if results:
            headers = ["ID", "Ism", "Foydalanuvchi nomi", "Guruh"]
            data = []
            for s in results:
                group_name = "N/D"
                if s.group_id and self.group_repo:
                    group = self.group_repo.get_by_id(s.group_id)
                    if group:
                        group_name = f"{s.group_id}: {group.name}"
                data.append([s.id, s.full_name, s.username, group_name])
            ConsoleIO.draw_table(headers, data)
        else:
            ConsoleIO.show_warning("So'rovingizga mos keladigan talabalar topilmadi.")
        
        input("\nEnter tugmasini bosing...")
