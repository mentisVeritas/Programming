class Fraction:
    def __init__(self, num, den):
        if den == 0:
            raise ZeroDivisionError("Деление на ноль невозможно")
        self.num = num
        self.den = den

    def _reduce(self):
        from math import gcd
        g = gcd(self.num, self.den)
        self.num //= g
        self.den //= g
        if self.den < 0:
            self.num, self.den = -self.num, -self.den

    def __add__(self, other):
        new_num = self.num * other.den + self.den * other.num
        new_den = self.den * other.den
        new_frac = Fraction(new_num, new_den)
        new_frac._reduce()
        return new_frac

    def __sub__(self, other):
        new_num = self.num * other.den - self.den * other.num
        new_den = self.den * other.den
        new_frac = Fraction(new_num,new_den)
        new_frac._reduce()
        return new_frac

    def __mul__(self, other):
        new_num = self.num * other.num
        new_den = self.den * other.den
        new_frac = Fraction(new_num, new_den)
        new_frac._reduce()
        return new_frac

    def __truediv__(self, other):
        new_num = self.num * other.den
        new_den = self.den * other.num
        if new_den == 0:
            raise ZeroDivisionError("Деление на ноль невозможно")
        new_frac = Fraction(new_num, new_den)
        new_frac._reduce()
        return new_frac

    def __eq__(self, other):
        return self.num * other.den == self.den * other.num

    def __repr__(self):
        return f'{self.num}/{self.den}'

a = Fraction(1, 2)
b = Fraction(3, 4)
c = Fraction(5, 6)
d = Fraction(7, 8)

left = a / b + c / d
right = (a * d + b * c) / (b * d)
print(left == right)