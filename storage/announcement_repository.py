import json
import os
from domain.announcement import Announcement

class AnnouncementRepository:
    def __init__(self, file_path="data/announcements.json"):
        self.file_path = file_path

    def _load_raw_data(self):
        if not os.path.exists(self.file_path):
            return []
        with open(self.file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_all(self):
        raw_data = self._load_raw_data()
        return [Announcement(**item) for item in raw_data]

    def get_latest(self, limit=5):
        """Получить последние N объявлений"""
        all_announcements = self.get_all()
        # Сортируем по дате (новые первыми)
        sorted_announcements = sorted(all_announcements, 
                                     key=lambda x: x.date, 
                                     reverse=True)
        return sorted_announcements[:limit]

    def get_by_id(self, announcement_id):
        announcements = self.get_all()
        for a in announcements:
            if str(a.id) == str(announcement_id):
                return a
        return None

    def save_all(self, announcements):
        data = [a.to_dict() for a in announcements]
        # Очищаем текст от проблемных символов перед сохранением
        for item in data:
            if 'message' in item and item['message']:
                # Удаляем суррогатные пары и другие проблемные символы
                message = item['message']
                try:
                    # Проверяем, что сообщение можно закодировать в UTF-8
                    message.encode('utf-8')
                except UnicodeEncodeError:
                    # Если есть проблема, заменяем проблемные символы
                    message = message.encode('utf-8', errors='replace').decode('utf-8')
                item['message'] = message
        with open(self.file_path, "w", encoding="utf-8", errors='replace') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def add(self, announcement):
        announcements = self.get_all()
        announcements.append(announcement)
        self.save_all(announcements)

    def delete(self, announcement_id):
        announcements = self.get_all()
        announcements = [a for a in announcements if str(a.id) != str(announcement_id)]
        self.save_all(announcements)
