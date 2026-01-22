# Goal: Simulate fetching data from multiple APIs concurrently.
# Instructions:
# 1.	Create a list of fake URLs (e.g., ["api/user", "api/product", "api/order"]).
# 2.	Write an async function fetch_data(url) that:
# o	Prints Fetching {url}...
# o	Waits for a random time between 1–3 seconds.
# o	Returns "Data from {url}".
# 3.	Use asyncio.gather() to fetch all data concurrently and print results.
# Hint: Use random.randint() for delay time.


import asyncio
import time
import random

URLs = ["api/user", "api/product", "api/order"]


async def fetch_data(url):
    print(f"🔄Fetching {url} ...")
    await asyncio.sleep(random.randint(1, 3))
    print(f"✅️Data from {url}")


async def main():
    start = time.time()

    task = [fetch_data(url) for url in URLs]
    await asyncio.gather(*task)
    end = time.time()
    print(f"⌛Run time {end - start:.2f} seconds")


asyncio.run(main())
