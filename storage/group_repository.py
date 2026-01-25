import json
import os
from domain.group import Group

class GroupRepository:
    def __init__(self, file_path="data/groups.json"):
        self.file_path = file_path

    def _load_raw_data(self):
        if not os.path.exists(self.file_path):
            return []
        with open(self.file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_all(self):
        raw_data = self._load_raw_data()
        return [Group(**item) for item in raw_data]

    def get_by_id(self, group_id):
        groups = self.get_all()
        for g in groups:
            if str(g.id) == str(group_id):
                return g
        return None

    def save_all(self, groups):
        data = [g.to_dict() for g in groups]
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def add(self, group):
        groups = self.get_all()
        groups.append(group)
        self.save_all(groups)

    def delete(self, group_id):
        groups = self.get_all()
        groups = [g for g in groups if str(g.id) != str(group_id)]
        self.save_all(groups)

    def update(self, group):
        groups = self.get_all()
        for i, g in enumerate(groups):
            if str(g.id) == str(group.id):
                groups[i] = group
                break
        self.save_all(groups)
