class AnalyticsService:
    @staticmethod
    def get_academic_status(avg_grade, attendance_pct):
        """Ikki mezon bo'yicha talaba statusini aniqlaydi"""
        if attendance_pct < 50 or avg_grade < 40:
            return "CRITICAL RISK"
        elif attendance_pct < 75 or avg_grade < 60:
            return "AT RISK"
        elif avg_grade >= 85 and attendance_pct >= 90:
            return "EXCELLENT"
        return "GOOD / STABLE"

    @staticmethod
    def generate_progress_bar(percent, length=15):
        """Vizual bar yaratadi [█████-----] 50%"""
        percent = max(0, min(100, percent))  # 0-100 cheklash
        filled_len = int(length * percent // 100)
        bar = "█" * filled_len + "░" * (length - filled_len)
        return f"[{bar}] {percent:.1f}%"

    def get_system_summary(self, user_repo, grade_repo):
        """Administrator uchun statistika"""
        users = user_repo.get_all()
        students = [u for u in users if u.role == "Student"]
        grades = grade_repo.get_all()

        avg_global = sum(float(g.grade) for g in grades) / len(grades) if grades else 0

        return {
            "total_users": len(users),
            "students_count": len(students),
            "avg_score": round(avg_global, 2)
        }

    @staticmethod
    def analyze_trend(grades_list, num_recent=3):
        """Trend tahlili: oxirgi N ta baholarni o'rtacha bilan solishtirish"""
        if not grades_list or len(grades_list) < num_recent:
            return None, None  # Ma'lumotlar yetarli emas
        
        # Sanaga ko'ra saralash (oxirgilari birinchi)
        sorted_grades = sorted(grades_list, key=lambda x: x.date, reverse=True)
        recent_grades = sorted_grades[:num_recent]
        older_grades = sorted_grades[num_recent:] if len(sorted_grades) > num_recent else []
        
        recent_avg = sum(float(g.grade) for g in recent_grades) / len(recent_grades)
        older_avg = sum(float(g.grade) for g in older_grades) / len(older_grades) if older_grades else recent_avg
        
        trend_direction = "up" if recent_avg > older_avg else ("down" if recent_avg < older_avg else "stable")
        return recent_avg, trend_direction

    @staticmethod
    def check_correlation(avg_grade, attendance_pct, threshold_grade=60, threshold_attendance=75):
        """Korrelyatsiyani tekshirish: past davomat + past baholar = xavf"""
        if avg_grade < threshold_grade and attendance_pct < threshold_attendance:
            return True, "CRITICAL: Low grades correlate with low attendance"
        elif avg_grade < threshold_grade:
            return False, "Low grades detected"
        elif attendance_pct < threshold_attendance:
            return False, "Low attendance detected"
        return False, None

    @staticmethod
    def get_top_students(students_data, top_n=5):
        """O'rtacha baho bo'yicha top N talabalarni qaytaradi"""
        sorted_students = sorted(students_data, key=lambda x: x.get('avg_grade', 0), reverse=True)
        return sorted_students[:top_n]

    @staticmethod
    def get_bottom_students(students_data, bottom_n=5):
        """Bottom N talabalarni qaytaradi (orqada qolganlar)"""
        sorted_students = sorted(students_data, key=lambda x: x.get('avg_grade', 100))
        return sorted_students[:bottom_n]