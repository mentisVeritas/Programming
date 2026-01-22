class Money:
    rates = {
        "USD": 1.0,
        "EUR": 1.1,
        "UZS": 12600,
        "GBP": 1.25,
    }

    def __init__(self, amount, currency):
        if currency.upper() not in Money.rates:
            raise ValueError(f"Неизвестная валюта: {currency}")
        self.amount = float(amount)
        self.currency = currency.upper()

    def _to_usd(self):
        return self.amount / Money.rates[self.currency]

    def _convert_to(self, target_currency):
        usd_value = self._to_usd()
        target_amount = usd_value * Money.rates[target_currency]
        return Money(target_amount, target_currency)

    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        other_converted = other._convert_to(self.currency)
        total = self.amount + other_converted.amount
        return Money(total, self.currency)

    def __sub__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        other_converted = other._convert_to(self.currency)
        diff = self.amount - other_converted.amount
        return Money(diff, self.currency)

    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return abs(self._to_usd() - other._to_usd()) < 1e-9

    def __lt__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self._to_usd() < other._to_usd()

    def __gt__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self._to_usd() > other._to_usd()

    def __repr__(self):
        return f"Money({self.amount:.2f}, '{self.currency}')"

    def __float__(self):
        return self._to_usd()