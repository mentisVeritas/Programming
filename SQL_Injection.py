import sqlite3

# =================================
# 1. ФЕЙКОВАЯ РАСШИРЕННАЯ БАЗА
# =================================
conn = sqlite3.connect(':memory:')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT,
    password TEXT,
    email TEXT,
    role TEXT,
    balance INTEGER
)
''')

users = [
    ('alice', '1234', 'alice@mail.com', 'user', 1200),
    ('bob', 'password', 'bob@mail.com', 'admin', 9000),
    ('charlie', 'qwerty', 'charlie@mail.com', 'user', 450),
    ('david', '1111', 'david@mail.com', 'user', 300)
]

cursor.executemany(
    "INSERT INTO users (username, password, email, role, balance) VALUES (?, ?, ?, ?, ?)",
    users
)
conn.commit()

print("Фейковая расширенная база создана ✅")


# =================================
# 2. УЯЗВИМЫЙ ЛОГИН
# =================================
def login_unsafe():
    username = input("Введите логин: ")
    password = input("Введите пароль: ")

    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    print(f"\nSQL запрос:\n{query}\n")

    try:
        cursor.execute(query)
        result = cursor.fetchall()

        if result:
            print("ВХОД ВЫПОЛНЕН ✅")
            for user in result:
                print(user)
        else:
            print("Ошибка входа ❌")

    except Exception as e:
        print("Ошибка SQL:", e)


# =================================
# 3. БЕЗОПАСНЫЙ ЛОГИН
# =================================
def login_safe():
    username = input("Введите логин: ")
    password = input("Введите пароль: ")

    query = "SELECT * FROM users WHERE username = ? AND password = ?"
    cursor.execute(query, (username, password))
    result = cursor.fetchall()

    if result:
        print("БЕЗОПАСНЫЙ ВХОД ✅")
        for user in result:
            print(user)
    else:
        print("Безопасный вход отклонён ❌")


# =================================
# 4. МЕНЮ ДЛЯ ДЕМОНСТРАЦИИ
# =================================
while True:
    print("""
1 — Уязвимый вход (SQL Injection)
2 — Безопасный вход
3 — Выйти
""")

    choice = input("Выберите вариант: ")

    if choice == "1":
        login_unsafe()
    elif choice == "2":
        login_safe()
    elif choice == "3":
        print("Выход.")
        break
    else:
        print("Неверный выбор.")