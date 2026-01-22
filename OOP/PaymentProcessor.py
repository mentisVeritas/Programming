from abc import ABC, abstractmethod


class PaymentProcessor(ABC):
    @abstractmethod
    def process(self, amount):
        pass


class PayPalProcessor(PaymentProcessor):
    def process(self, amount):
        print(f'{amount} сум была оплачена с помощью PayPalProcessor')


class CardProcessor(PaymentProcessor):
    def process(self, amount):
        print(f'{amount} сум была оплачена с помощью CardProcessor')


class CryptoProcessor(PaymentProcessor):
    def process(self, amount):
        print(f'{amount} сум была оплачена с помощью CryptoProcessor')


PayPal = PayPalProcessor()
Card = CardProcessor()
Crypto = CryptoProcessor()

PayPal.process(200)
Card.process(300)
Crypto.process(400)
