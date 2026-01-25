class Group:
    def __init__(self, id=None, group_id=None, name=None, curriculum_subject_ids=None):
        # Поддержка обоих форматов: id (из JSON) или group_id (при создании)
        self.id = id or group_id
        self.name = name
        self.curriculum_subject_ids = curriculum_subject_ids or []  # Список ID предметов в учебном плане

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "curriculum_subject_ids": self.curriculum_subject_ids
        }
