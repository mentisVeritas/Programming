from abc import ABC, abstractmethod

class PaymentGateway(ABC):

    def log_payment(self, amount):
        print(f"Payment started: {amount}")

    @abstractmethod
    def pay(self, amount):
        pass

class StripePayment(PaymentGateway):
    def pay(self, amount):
        self.log_payment(amount)
        print("Paid via Stripe")

gateway = StripePayment()
gateway.pay(100)