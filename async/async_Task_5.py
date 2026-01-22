import asyncio
import random

async def producer(queue):
    for _ in range(5):
        item = random.randint(1, 100)
        await queue.put(item)
        print(f"📦 Produced: {item}")
    await queue.put(None)  # сигнал завершения


async def consumer(queue):
    while True:
        item = await queue.get()
        if item is None:  # конец данных
            break
        print(f"🛒 Consumed: {item}")


async def main():
    queue = asyncio.Queue()
    await asyncio.gather(
        producer(queue),
        consumer(queue)
    )

asyncio.run(main())