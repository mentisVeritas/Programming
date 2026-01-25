from datetime import datetime

class Validator:
    @staticmethod
    def is_valid_date(date_str):
        """Проверка даты на реальность"""
        if not date_str: return False
        try:
            # Пытаемся превратить строку в реальный объект даты
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            # Не даем вводить даты из будущего более чем на год
            if dt.year > datetime.now().year + 1 or dt.year < 2000:
                return False
            return True
        except ValueError:
            return False

    @staticmethod
    def is_valid_score(score_str, min_val=0, max_val=100):
        """Проверка числовых значений"""
        try:
            val = float(score_str)
            return min_val <= val <= max_val
        except ValueError:
            return False

    @staticmethod
    def is_valid_username(username, existing_users):
        """Проверка логина (длина и уникальность)"""
        if len(username) < 3: return False
        for u in existing_users:
            if u.username == username:
                return False
        return True

    @staticmethod
    def student_exists(student_id, user_repo):
        """Проверка существования студента в базе"""
        student = user_repo.get_by_id(student_id)
        return student is not None and student.role == "Student"

    @staticmethod
    def search_students(query, user_repo):
        """Поиск студентов по подстроке имени (Substring Search)"""
        all_users = user_repo.get_all()
        students = [u for u in all_users if u.role == "Student"]
        query_lower = query.lower()
        return [s for s in students if query_lower in s.full_name.lower() or query_lower in s.username.lower()]

    @staticmethod
    def validate_triple_intersection(teacher, group_id, subject_id, group_repo):
        """
        Проверка тройного пересечения:
        Учитель может поставить оценку только если:
        1. Учитель прикреплен к этой Группе
        2. Учитель ведет этот Предмет
        3. Этот Предмет входит в учебный план (Curriculum) этой группы
        """
        # Проверка 1: Учитель прикреплен к группе
        if group_id not in teacher.assigned_groups:
            return False, "Учитель не прикреплен к этой группе"
        
        # Проверка 2: Учитель ведет этот предмет
        if subject_id not in teacher.assigned_subjects:
            return False, "Учитель не ведет этот предмет"
        
        # Проверка 3: Предмет входит в учебный план группы
        group = group_repo.get_by_id(group_id)
        if not group:
            return False, "Группа не найдена"
        
        if subject_id not in group.curriculum_subject_ids:
            return False, "Предмет не входит в учебный план группы"
        
        return True, "Валидно"