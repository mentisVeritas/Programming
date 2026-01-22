class CallCounter:
    def __init__(self):
        self.count = 0

    def __call__(self, *args, **kwargs):
        self.count += 1
        return f'Called {self.count} time(s).'

    def reset(self):
        self.count = 0

    def __repr__(self):
        return f'Called {self.count} time(s).'

