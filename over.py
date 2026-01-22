# Overloading
class Calculator:
    def add(self, *args):
        return sum(args)


c = Calculator()
print(c.add(5))  # 5
print(c.add(5, 10))  # 15
print(c.add(1, 2, 3))  # 6


# Overriding
class Assignment:
    def P(self):
        return ''

    def M(self):
        return ''

    def D(self):
        return ''

class Programming(Assignment):
    def P(self):
        return 'Programming Pass'

    def M(self):
        return 'Programming Merite'

    def D(self):
        return 'Programming Distinction'