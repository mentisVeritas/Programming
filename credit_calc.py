def calc(amount, months, percent):
    ppm = percent / 100 / 12
    k = (ppm * (1 + ppm) ** months) / ((1 + ppm) ** months - 1)
    payment = amount * k

    rows = []
    balance = amount

    for m in range(1, months + 1):
        interest = balance * ppm
        principal = payment - interest
        balance -= principal

        rows.append([
            str(m),
            f'{payment:.2f}',
            f'{principal:.2f}',
            f'{interest:.2f}',
            f'{balance:.2f}'
        ])

    headers = ['Месяц', 'Платёж', 'Тело долга', 'Проценты', 'Остаток']

    # считаем ширину колонок
    widths = [
        max(len(headers[i]), max(len(row[i]) for row in rows))
        for i in range(len(headers))
    ]

    def print_row(row):
        return ' | '.join(row[i].center(widths[i]) for i in range(len(row)))

    sep = '-+-'.join('-' * w for w in widths)

    print(print_row(headers))
    print(sep)
    for row in rows:
        print(print_row(row))

calc(30000000000000, 18, 15)
