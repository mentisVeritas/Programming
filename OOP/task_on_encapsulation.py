from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from copy import deepcopy  # добавили для глубокой копии

AUDIT_LOG: List[str] = []


class AuditMixin:
    def log(self, message: str) -> None:
        AUDIT_LOG.append(message)


@dataclass
class StudentProfile:
    name: str
    group: str
    __gpa: float = 0.0  # надо использовать __ чтобы скрыть
    __grades: List[int] = field(default_factory=list)  # надо использовать __ чтобы скрыть
    meta: Dict[str, Any] = field(default_factory=dict)

    @property
    def grades(self) -> List[int]:
        return self.__grades.copy()  # возвращаем копию для безопасности

    @grades.setter
    def grades(self, value: int) -> None:
        # добавляем одну оценку в конец списка
        self.__grades.append(value)

    # def set_gpa(self, value: float) -> None:
    #     if value < 0 or value > 4.0:
    #         raise ValueError("GPA out of range")
    #     self.__gpa = value # получаем доступ к приватным через __

    @property
    def gpa(self) -> float:
        return self.__gpa  # получаем доступ к приватным через __

    # сразу
    @gpa.setter
    def gpa(self, value: float) -> None:
        if value < 0 or value > 4.0:
            raise ValueError("GPA out of range")
        self.__gpa = value  # получаем доступ к приватным через __

    def attach_metadata(self, key: str, value: Any) -> None:
        self.meta[key] = value


class GradeBook(AuditMixin):
    __slots__ = ("semester", "current_student", "_GradeBook__students")
    # __students: Dict[str, StudentProfile] = {}

    def __init__(self, semester: str):
        self.semester = semester
        self.current_student: Optional[StudentProfile] = None
        self.__students: Dict[
            str, StudentProfile] = {}  # приватное хранилище на уровне экземпляра, недоступное через класс

    def get_or_create_student(self, name: str, group: str) -> StudentProfile:
        if name not in self.__students:
            self.__students[name] = StudentProfile(name=name, group=group)
            self.log(f"[GradeBook] Created student profile for {name}")
        self.current_student = self.__students[name]
        return self.current_student

    def add_grade(self, grade: int) -> None:
        if not self.current_student:
            raise RuntimeError("No active student selected")
        grades = self.current_student.grades
        self.current_student.grades = grade
        self.log(f"[GradeBook] Added grade {grade} for {self.current_student.name}")


    # def get_all_students(self) -> Dict[str, StudentProfile]:
    #     return self.__students.copy()

    def get_all_students(self) -> Dict[str, StudentProfile]:

        # res = {}
        # for name, student in self.__students.items():
        #     # создаём копию данных, чтобы нельзя было поменять оригинал
        #     res[name] = StudentProfile(name=name, group=student.group, meta=student.meta)
        #     for i in student.grades:
        #         res[name].grades = i
        #     res[name].gpa = student.gpa

        return deepcopy(self.__students) # deepcopy для полной защиты списка

    def override_gpa(self, name: str, new_gpa: float) -> None:
        student = self.__students.get(name)
        if not student:
            raise KeyError(name)
        student.gpa = new_gpa
        self.log(f"[GradeBook] GPA for {name} forcefully set to {new_gpa}")

    def get_student_profile(self, name: str) -> Optional[StudentProfile]:
        return self.__students.get(name)


class AccessControlledGradeBook(GradeBook):
    __slots__ = ("_AccessControlledGradeBook__access_level",)

    def __init__(self, semester: str, access_level: str):
        super().__init__(semester)
        self.__access_level = access_level

    @property
    def access_level(self):
        return self.__access_level

    @access_level.setter
    def access_level(self, value):
        pass

    def add_grade(self, grade: int) -> None:
        if self.__access_level not in ("admin", "teacher"):
            self.log(f"[AccessControlledGradeBook] Denied adding grade {grade}")
            return
        super().add_grade(grade)

    def override_gpa(self, name: str, new_gpa: float) -> None:
        if self.__access_level != "admin":
            self.log(f"[AccessControlledGradeBook] Unauthorized GPA override attempt for {name}")
            return
        super().override_gpa(name, new_gpa)

    def print_report(self) -> None:
        for name, student in super().get_all_students().items():
            print(f"{name} ({student.group}) -> GPA: {student.gpa}, grades: {student.grades}")


def demo_script():
    gb = AccessControlledGradeBook(semester="Fall 2025", access_level="teacher")

    s1 = gb.get_or_create_student("Ali", "CS-202")
    s2 = gb.get_or_create_student("Laylo", "CS-202")

    gb.current_student = s1
    gb.add_grade(5)
    gb.add_grade(4)

    gb.current_student = s2
    gb.add_grade(3)
    gb.add_grade(5)

    gb.access_level = "admin"
    # gb._AccessControlledGradeBook__access_level = "admin"
    gb.override_gpa("Ali", 4.0)

    students = gb.get_all_students()
    students["Ali"].grades = 999

    # s1._grades.append(1)
    # s1._gpa = -10
    # s2._grades.clear()
    # gb._GradeBook__students.clear()

    students = gb.get_all_students()
    students["Ali"] = StudentProfile(name="Hacked", group="XXX")

    gb.print_report()

    print("AUDIT LOG:", AUDIT_LOG)


if __name__ == "__main__":
    demo_script()
