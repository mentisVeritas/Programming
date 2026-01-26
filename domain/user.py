from abc import ABC, abstractmethod
import hashlib

class User(ABC):
    def __init__(self, user_id, username, password_hash, full_name, role, 
                 group_id=None, assigned_subjects=None, assigned_groups=None, 
                 needs_password_change=False):
        self.id = user_id
        self.username = username
        # Ikkala formatni qo'llab-quvvatlash: xesh (64 belgi) yoki oddiy parol
        self.__password_hash = password_hash
        self.full_name = full_name
        self.role = role
        self.group_id = group_id  # Talabalar uchun: guruh ID
        self.assigned_subjects = assigned_subjects or []  # O'qituvchilar uchun: fanlar ID ro'yxati
        self.assigned_groups = assigned_groups or []  # O'qituvchilar uchun: guruhlar ID ro'yxati
        self.needs_password_change = needs_password_change  # Parolni majburiy o'zgartirish flagi
    
    def is_password_hashed(self):
        """Parol xeshlangan yoki yo'qligini tekshiradi"""
        return len(self.__password_hash) == 64

    @staticmethod
    def hash_password(password):
        """Parolni SHA-256 bilan xeshlash"""
        return hashlib.sha256(password.encode()).hexdigest()

    def check_password(self, raw_password):
        """Parolni tekshirish: xeshlangan va oddiy parollarni qo'llab-quvvatlaydi"""
        # Agar bazadagi parol xesh bo'lsa (SHA-256 uchun 64 belgi), xesh orqali tekshiramiz
        if len(self.__password_hash) == 64:
            password_hash = self.hash_password(raw_password)
            return self.__password_hash == password_hash
        else:
            # Agar parol qisqa bo'lsa (xesh emas), to'g'ridan-to'g'ri tekshiramiz (orqaga moslik uchun)
            return self.__password_hash == raw_password

    def set_password(self, new_password, needs_change=False):
        """Yangi parol o'rnatish (avtomatik xeshlanadi)"""
        self.__password_hash = self.hash_password(new_password)
        self.needs_password_change = needs_change

    def get_password_hash(self):
        """Parol xeshini olish (JSON ga saqlash uchun)"""
        return self.__password_hash

    @abstractmethod
    def get_dashboard_data(self):
        """Polimorfizm: har bir foydalanuvchi turi menyu uchun o'z ma'lumotlarini qaytaradi"""
        pass

    def to_dict(self):
        """JSON ga saqlash uchun"""
        result = {
            "id": self.id,
            "username": self.username,
            "password_hash": self.__password_hash,  # Xesh yoki oddiy parol bo'lishi mumkin
            "full_name": self.full_name,
            "role": self.role,
            "needs_password_change": self.needs_password_change
        }
        
        # Rolga qarab maydonlarni qo'shamiz
        if self.role == "Student" and self.group_id:
            result["group_id"] = self.group_id
        elif self.role == "Teacher":
            if self.assigned_subjects:
                result["assigned_subjects"] = self.assigned_subjects
            if self.assigned_groups:
                result["assigned_groups"] = self.assigned_groups
        
        return result