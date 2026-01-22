class Assignment:
    def __init__(self, name, assignment_name):
        self.name = name
        self.assignment_name = assignment_name

    def d(self):
        return f"{self.name} marks the assignment '{self.assignment_name}' with a D"

    def m(self):
        return f"{self.name} marks the assignment '{self.assignment_name}' with an M"

    def p(self):
        return f"{self.name} passes the assignment '{self.assignment_name}' with a P"

    def resubmit(self):
        return f"{self.name} resubmits the assignment '{self.assignment_name}'"

    def retake(self):
        return f"{self.name} retakes the assignment '{self.assignment_name}'"

    def remodule(self):
        return f"{self.name} remodules the assignment '{self.assignment_name}'"


Begzad = Assignment("Begzad", "OOP")

print(Begzad.d())
print(Begzad.m())
print(Begzad.p())
print(Begzad.resubmit())
print(Begzad.retake())
print(Begzad.remodule())