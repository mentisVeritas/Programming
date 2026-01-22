# ============================================================
# 📘 BUSINESS MEMO — Анализ и рефлексия по проекту
# Автор: Begzad Kenesbaev
# ============================================================

# 💼 Бизнес-обоснование
# Использование dunder-методов в данном проекте делает классы более
# "бизнес-дружественными" и понятными для аналитиков.
# Благодаря таким методам:
# 1. Классы Product и SalesOrder становятся интуитивными — можно использовать их
#    методы чтобы оптимизировать работу с базой данных.
# 2. Это повышает читаемость и снижает риск ошибок при анализе данных:
#    аналитик видит реальный бизнес-объект (товар, заказ), а не сложные структуры.
# 3. __getitem__ позволяет получать ключевые метрики (маржу, ROI)
#    без писания более сложных циклов в коде, а также позволяет
#    обеспечить более удобный доступ к метрикам по ключу.
# 4. __repr__ и __str__ обеспечивают единообразие отчётов и логов:
#    разработчики видят “сырой” вид объекта, а пользователи — понятный текст.
# 5. Такой подход ускоряет разработку и улучшает интеграцию с аналитическими
#    инструментами и BI-системами (например, при выгрузке данных о заказах).

# ⚙️ Технический риск
# Сравнение товаров по SKU (__eq__) может привести к ошибкам, если SKU заданы
# неправильно или неуникально. Например, два разных продукта с одинаковым SKU
# будут считаться идентичными, что может исказить отчётность или привести
# к неверному объединению запасов. Поэтому важно поддерживать строгую политику
# уникальности SKU в базе данных и системе управления складом.

# ============================================================


class Product:
    expectation_list = {}

    def __init__(self, sku, name, cost_price, selling_price, stock_quantity):
        self.sku = sku
        self.name = name
        self.cost_price = cost_price
        self.selling_price = selling_price
        self.stock_quantity = stock_quantity

    def __repr__(self):
        # Product(sku="PROD-001", name="Sample", cost_price=10.00, selling_price=25.00, stock_quantity=100)
        return (f"Product(sku={self.sku!r}, "
                f"name={self.name!r}, "
                f"cost_price={self.cost_price!r}, "
                f"selling_price={self.selling_price!r}, "
                f"stock_quantity={self.stock_quantity!r})")

    def __str__(self):
        # "Wireless Mouse (MB-2024) - Stock: 50"
        return f"{self.name} ({self.sku}) - Stock: {self.stock_quantity}"

    def __eq__(self, other):
        return self.sku == other.sku

    def __gt__(self, other):
        return self.selling_price - self.cost_price > other.selling_price - other.cost_price

    def __lt__(self, other):
        return self.selling_price - self.cost_price < other.selling_price - other.cost_price

    def __add__(self, other):
        if self.sku != other.sku:
            raise ValueError("Нельзя объединить товары с разными SKU")
        for customer_id, sku_list in list(Product.expectation_list.items()):
            if other.sku in sku_list:
                print(f'Ожидаемый товар "{other.name}" уже в наличии!\n'
                      f'Успей сделать заказ!\n')
                sku_list.remove(other.sku)
            if not sku_list:
                del Product.expectation_list[customer_id]

        return Product(
            self.sku,
            self.name,
            self.cost_price,
            self.selling_price,
            self.stock_quantity + other.stock_quantity
        )

    def add_to_expectation_list(self, customer_id):
        if customer_id not in Product.expectation_list:
            Product.expectation_list[customer_id] = []
        if self.sku not in Product.expectation_list[customer_id]:
            Product.expectation_list[customer_id].append(self.sku)

    def __getitem__(self, key):
        if key == "margin":
            return self.selling_price - self.cost_price
        elif key == 'roi':
            return (self.selling_price - self.cost_price) * 100 / self.cost_price
        else:
            raise KeyError(f"Неизвестный ключ {key}")


class SalesOrder:

    def __init__(self, order_id, customer_id):
        self.order_id = order_id
        self.customer_id = customer_id
        self.products = []

    def __len__(self):
        return len(self.products)

    def __contains__(self, product):
        return product in self.products

    def __iadd__(self, product: Product):
        self.products.append(product)
        return self

    def __isub__(self, other):
        self.products.remove(other)
        return self

    def __bool__(self):
        return bool(self.products)


def process_order(order: SalesOrder):
    if not order:
        print("Заказ пуст. Добавьте хотя бы один товар.")
        return

    for p in order.products:
        if p.stock_quantity <= 0:
            print(f"❌ Товар '{p.name}' отсутствует в наличии.")
            print("Мы уведомим вас, как только он появится.")
            p.add_to_expectation_list(cus_id=order.customer_id)
            return
        else:
            print(f"🛒 Покупка товара '{p.name}' пройдена успешно.")
        p.stock_quantity -= 1

    print(f"✅ Заказ {order.order_id} успешно обработан!")
    print(f"📦 Всего товаров: {len(order.products)}")


# =========================
# Симуляция работы Product и SalesOrder
# =========================

# Создаём товары
mouse = Product("MB-2024", "Ergonomic Mouse", 25.00, 59.99, 0)  # мышка пока на складе 0
keyboard = Product("KB-2023", "Mechanical Keyboard", 45.00, 129.99, 25)

# Добавляем клиентов в список ожидания
mouse.add_to_expectation_list("CUST-001")  # клиент 1 ждёт мышку
mouse.add_to_expectation_list("CUST-002")  # клиент 2 ждёт мышку
keyboard.add_to_expectation_list("CUST-003")  # клиент 3 ждёт клавиатуру

print("\n📌 Список ожидания перед поступлением товара:")
print(Product.expectation_list)

# Новая партия мышек поступила на склад
new_mouse = Product("MB-2024", "Ergonomic Mouse", 25.00, 59.99, 50)
combined_mouse = mouse + new_mouse  # уведомит клиентов и объединит количество

print("\n📌 Список ожидания после поступления мышек:")
print(Product.expectation_list)

# Создаём заказ клиента
order_101 = SalesOrder("ORDER-101", "CUST-55")
order_101 += combined_mouse
order_101 += keyboard

# Выводим информацию о заказе
print("\n🛒 Информация о заказе:")
print(f"Всего товаров в заказе: {len(order_101)}")
print(f"Mouse в заказе? {'Да' if mouse in order_101 else 'Нет'}")
print(f"Keyboard в заказе? {'Да' if keyboard in order_101 else 'Нет'}")

# Обработка заказа
if order_101:
    print("\n⚡ Обработка заказа:")
    process_order(order_101)

# Проверка оставшихся товаров на складе
print("\n📦 Остатки на складе после обработки заказа:")
print(f"{combined_mouse} → Остаток: {combined_mouse.stock_quantity}")
print(f"{keyboard} → Остаток: {keyboard.stock_quantity}")