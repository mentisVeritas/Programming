from datetime import datetime

class Announcement:
    def __init__(self, id=None, announcement_id=None, message=None, author=None, date=None):
        # Поддержка обоих форматов: id (из JSON) или announcement_id (при создании)
        self.id = id or announcement_id
        self.message = message
        self.author = author
        self.date = date or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        return {
            "id": self.id,
            "message": self.message,
            "author": self.author,
            "date": self.date
        }
