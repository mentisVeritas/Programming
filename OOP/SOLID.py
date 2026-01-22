# -------------------------------
# 1️⃣ S — Single Responsibility (Единственная ответственность)
# -------------------------------
class Report:
    def generate(self):
        print("Generating report...")  # только отчёт


class EmailSender:
    def send(self, report):
        print(f"Sending report: {report}")  # только отправка отчёта


r = Report()
r.generate()  # Генерация отчёта
e = EmailSender()
e.send("Monthly Report")  # Отправка отчёта


# Почему важно:
# Разделяя обязанности, можно менять отправку писем без риска сломать генерацию отчётов.
# Код становится понятным и проще поддерживать.

# -------------------------------
# 2️⃣ O — Open/Closed (Открытость/Закрытость)
# -------------------------------
class ReportBase:
    def generate(self):
        pass


class PDFReport(ReportBase):
    def generate(self):
        print("PDF report generated")


class ExcelReport(ReportBase):
    def generate(self):
        print("Excel report generated")


reports = [PDFReport(), ExcelReport()]
for rep in reports:
    rep.generate()


# Почему важно:
# Добавление новых типов отчётов не ломает старый код.
# Код остаётся стабильным и легко расширяемым.

# -------------------------------
# 3️⃣ L — Liskov Substitution (Подстановка Лисков)
# -------------------------------
class Bird:
    def fly(self):
        print("I can fly")


class Sparrow(Bird):
    pass


class Penguin(Bird):
    def fly(self):
        raise Exception("I can't fly")  # Нарушает LSP


def make_bird_fly(bird):
    bird.fly()


make_bird_fly(Sparrow())  # Работает


# make_bird_fly(Penguin())  # Ошибка!

# Почему важно:
# Подклассы должны вести себя как родитель, иначе код ломается.
# Это помогает писать предсказуемый и безопасный код.

# -------------------------------
# 4️⃣ I — Interface Segregation (Разделение интерфейсов)
# -------------------------------
class Workable:
    def work(self):
        print("Working...")


class Eatable:
    def eat(self):
        print("Eating...")


class Human(Workable, Eatable):
    pass


class Robot(Workable):
    pass


h = Human()
h.work()  # Working...
h.eat()  # Eating...
r = Robot()
r.work()  # Working...


# r.eat() → роботу не нужен метод eat

# Почему важно:
# Каждый класс реализует только нужные методы.
# Код проще читать, тестировать и поддерживать.

# -------------------------------
# 5️⃣ D — Dependency Inversion (Инверсия зависимостей)
# -------------------------------
class PaymentGateway:
    def pay(self, amount):
        pass  # интерфейс


class StripeGateway(PaymentGateway):
    def pay(self, amount):
        print(f"Paid {amount} with Stripe")


class PaypalGateway(PaymentGateway):
    def pay(self, amount):
        print(f"Paid {amount} with PayPal")


class PaymentProcessor:
    def __init__(self, gateway: PaymentGateway):
        self.gateway = gateway

    def process(self, amount):
        self.gateway.pay(amount)


processor1 = PaymentProcessor(StripeGateway())
processor1.process(100)  # Оплачено через Stripe

processor2 = PaymentProcessor(PaypalGateway())
processor2.process(200)  # Оплачено через PayPal

# Почему важно:
# Процессор не зависит от конкретного платежного сервиса.
# Можно менять Stripe на PayPal без изменения основного кода.
# Код гибкий, расширяемый и легко поддерживаемый.
