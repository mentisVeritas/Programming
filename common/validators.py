from datetime import datetime

class Validator:
    @staticmethod
    def is_valid_date(date_str):
        """Sananing haqiqiyligini tekshirish"""
        if not date_str: return False
        try:
            # Qatorni haqiqiy sana obyektiga aylantirishga harakat qilamiz
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            # Kelajakdagi sanalarni bir yildan ko'p kiritishga ruxsat bermaymiz
            if dt.year > datetime.now().year + 1 or dt.year < 2000:
                return False
            return True
        except ValueError:
            return False

    @staticmethod
    def is_valid_score(score_str, min_val=0, max_val=100):
        """Raqamli qiymatlarni tekshirish"""
        try:
            val = float(score_str)
            return min_val <= val <= max_val
        except ValueError:
            return False

    @staticmethod
    def is_valid_username(username, existing_users):
        """Login tekshirish (uzunlik va noyoblik)"""
        if len(username) < 3: return False
        for u in existing_users:
            if u.username == username:
                return False
        return True

    @staticmethod
    def student_exists(student_id, user_repo):
        """Bazada talaba mavjudligini tekshirish"""
        student = user_repo.get_by_id(student_id)
        return student is not None and student.role == "Student"

    @staticmethod
    def search_students(query, user_repo):
        """Talabalarni ism qismi bo'yicha qidirish (Substring Search)"""
        all_users = user_repo.get_all()
        students = [u for u in all_users if u.role == "Student"]
        query_lower = query.lower()
        return [s for s in students if query_lower in s.full_name.lower() or query_lower in s.username.lower()]

    @staticmethod
    def validate_triple_intersection(teacher, group_id, subject_id, group_repo):
        """
        Uch tomonlama kesishishni tekshirish:
        O'qituvchi baho qo'sha oladi faqat agar:
        1. O'qituvchi bu Guruhga biriktirilgan
        2. O'qituvchi bu Fanni o'qitadi
        3. Bu Fan guruhning o'quv rejasi (Curriculum) ga kiradi
        """
        # Tekshiruv 1: O'qituvchi guruhga biriktirilgan
        if group_id not in teacher.assigned_groups:
            return False, "O'qituvchi bu guruhga biriktirilmagan"
        
        # Tekshiruv 2: O'qituvchi bu fanni o'qitadi
        if subject_id not in teacher.assigned_subjects:
            return False, "O'qituvchi bu fanni o'qitmaydi"
        
        # Tekshiruv 3: Fan guruhning o'quv rejasiga kiradi
        group = group_repo.get_by_id(group_id)
        if not group:
            return False, "Guruh topilmadi"
        
        if subject_id not in group.curriculum_subject_ids:
            return False, "Fan guruhning o'quv rejasiga kirmaydi"
        
        return True, "Yaroqli"