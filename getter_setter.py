# getter setter

class Student:
    def __init__(self, name, rating):
        self.name = name
        self.__rating = rating

    def set_rating(self, value):
        if not 0 < value < 100:
            raise ValueError("Rating must be between 0 and 100")
        self.__rating = value

    def get_status(self):
        if self.__rating >= 60:
            return "Passed"
        return "Failed"



s = Student("Alex", 50)
print(s.get_status())
s.set_rating(80)
print(s.get_status())



