class Subject:
    def __init__(self, id=None, subject_id=None, name=None):
        # Поддержка обоих форматов: id (из JSON) или subject_id (при создании)
        self.id = id or subject_id
        self.name = name

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name
        }
