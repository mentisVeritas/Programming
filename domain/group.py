class Group:
    def __init__(self, id=None, group_id=None, name=None, curriculum_subject_ids=None):
        # Ikkala formatni qo'llab-quvvatlash: id (JSON dan) yoki group_id (yaratishda)
        self.id = id or group_id
        self.name = name
        self.curriculum_subject_ids = curriculum_subject_ids or []  # O'quv rejasidagi fanlar ID ro'yxati

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "curriculum_subject_ids": self.curriculum_subject_ids
        }
