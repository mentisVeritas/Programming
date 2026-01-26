# services/auth_service.py
from common.exceptions import AuthenticationError


class AuthService:
    def __init__(self, user_repo):
        """
        Xizmat ma'lumotlarni tekshirishning sof mantiqiga javob beradi.
        U konsol yoki JSON fayllar haqida to'g'ridan-to'g'ri bilmaydi,
        u repozitoriy bilan ishlaydi.
        """
        self.user_repo = user_repo

    def authenticate(self, username, password):
        # Repozitoriy orqali foydalanuvchini qidiramiz
        user = self.user_repo.find_by_username(username)

        # Parolni tekshiramiz (inkapsulyatsiya uchun User obyekti metodidan foydalanamiz)
        if user and user.check_password(password):
            return user

        # Agar topilmasa yoki parol mos kelmasa — xato tashlaymiz
        raise AuthenticationError("Noto'g'ri foydalanuvchi nomi yoki parol!")