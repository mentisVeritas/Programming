class Vehicle:
    def __init__(self, brand, max_speed):
        self.brand = brand
        # --- Инкапсуляция ---
        self.__max_speed = max_speed  # приватное свойство

    # --- Абстракция ---
    def start_engine(self):

        print(f"{self.brand}: двигатель запущен 🔑")

    def drive(self):
        print(f"{self.brand} едет со скоростью до {self.__max_speed} км/ч")

    def get_max_speed(self):
        return self.__max_speed


# --- Наследование ---
class ElectricCar(Vehicle):
    def __init__(self, brand, max_speed, battery_capacity):
        super().__init__(brand, max_speed)
        self.battery_capacity = battery_capacity

    # --- Полиморфизм ---
    def start_engine(self):
        print(f"{self.brand}: бесшумный запуск ⚡ (электродвигатель активирован)")

    def charge(self):
        print(f"{self.brand}: заряд батареи — {self.battery_capacity} кВт·ч 🔋")


car1 = Vehicle("Toyota", 220)
car2 = ElectricCar("Tesla", 250, 100)

# Абстракция и инкапсуляция
car1.start_engine()
car1.drive()

# Наследование и полиморфизм
car2.start_engine()  # переопределённый метод
car2.drive()
car2.charge()