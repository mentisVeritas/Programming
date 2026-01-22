from abc import ABC, abstractmethod

# Абстрактный класс уведомления
class Notification(ABC):
    @abstractmethod
    def send(self, message):
        pass

# Подклассыx
class EmailNotification(Notification):
    def send(self, message):
        print(f"Email отправлено: {message}")

class SMSNotification(Notification):
    def send(self, message):
        print(f"SMS отправлено: {message}")

class PushNotification(Notification):
    def send(self, message):
        print(f"Push-уведомление отправлено: {message}")

# Использование
notifications = [
    EmailNotification(),
    SMSNotification(),
    PushNotification()
]

for notifier in notifications:
    notifier.send("Ваш заказ подтвержден!")