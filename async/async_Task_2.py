import asyncio
import time


async def task1():
    print("TASK 1 STARTED...")
    await asyncio.sleep(2)
    print("✅TASK 1 FINISHED")


async def task2():
    print("TASK 2 STARTED...")
    await asyncio.sleep(2)
    print("✅TASK 2 FINISHED")


async def task3():
    print("TASK 3 STARTED...")
    await asyncio.sleep(2)
    print("✅TASK 3 FINISHED")


start = time.time()

asyncio.run(task1())
asyncio.run(task2())
asyncio.run(task3())

end = time.time()

print(f"Run time {end - start:.2f} seconds")


async def main():
    start = time.time()

    tasks = [task1(), task2(), task3()]

    await asyncio.gather(*tasks)

    end = time.time()

    print(f"Run time {end - start:.2f} seconds\n\n")


asyncio.run(main())
