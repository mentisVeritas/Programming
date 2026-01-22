import asyncio
import random

MEALS = {'steak': 7, 'pasta': 5, 'soup': 3}
SALADS = {'caesar': 4, 'greek': 2, 'olivier': 6}
DESSERTS = {'cake': 5, 'icecream': 2, 'pudding': 4}


async def dish_preparation(name, menu):
    duration = max(menu[name] + random.uniform(-2, 2), 1)
    print(f"■ {name.capitalize()} is being prepared ({duration:.2f}s) 🧑‍🍳")
    await asyncio.sleep(duration)
    return name


def show_menu():
    print("\n📜 MENU")
    print("────────────────────────────")
    print("🍽 Main dishes:")
    for k, v in MEALS.items():
        print(f"   • {k.capitalize()} — {v}s")
    print("\n🥗 Salads:")
    for k, v in SALADS.items():
        print(f"   • {k.capitalize()} — {v}s")
    print("\n🍰 Desserts:")
    for k, v in DESSERTS.items():
        print(f"   • {k.capitalize()} — {v}s")
    print("────────────────────────────\n")


def parse_items(prompt, menu):
    while True:
        items = input(prompt).split(',')
        items = [i.strip().lower() for i in items if i.strip()]
        invalid = [i for i in items if i not in menu]
        if not items:
            print("⚠️ You must choose at least one item.")
        elif invalid:
            print(f"❌ Unknown items: {', '.join(invalid)}. Try again.")
        else:
            return items


async def main():
    show_menu()

    main_dishes = parse_items("Enter main dishes (comma separated, can repeat): ", MEALS)
    salads = parse_items("Choose salads (comma separated, can repeat): ", SALADS)
    desserts = parse_items("Choose desserts (comma separated, can repeat): ", DESSERTS)

    print("\n🧑‍🍳 Starting preparation...\n")

    tasks = []
    for dish in main_dishes:
        tasks.append(asyncio.create_task(dish_preparation(dish, MEALS)))
    for dish in salads:
        tasks.append(asyncio.create_task(dish_preparation(dish, SALADS)))
    for dish in desserts:
        tasks.append(asyncio.create_task(dish_preparation(dish, DESSERTS)))

    ready_meals = []
    ready_salads = []
    served_salads = []
    ready_desserts = []
    pending = set(tasks)

    while pending:
        done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
        for task in done:
            dish = task.result()
            if dish in MEALS:
                ready_meals.append(dish)
                print(f"■ {dish.capitalize()} is ready! 🥳")
            elif dish in SALADS:
                ready_salads.append(dish)
                print(f"■ {dish.capitalize()} is ready, waiting for main dishes... 🥗")
            elif dish in DESSERTS:
                ready_desserts.append(dish)
                print(f"■ {dish.capitalize()} is ready! 🍰")

        if len(ready_meals) == len(main_dishes):
            serving_line = f"■■ Serving all main dishes: {', '.join(ready_meals)} ✅"
            if ready_salads:
                serving_line += f" with salads: {', '.join(ready_salads)}"
                served_salads.extend(ready_salads)
                ready_salads.clear()
            print(serving_line)

            if ready_desserts and len(served_salads) == len(salads):
                print(f"■ Serving desserts: {', '.join(ready_desserts)} ✅")
                print("All dishes are served! 🎊")
                return

        if not pending:
            print("All dishes are served! 🎊")
            return


asyncio.run(main())