import asyncio
import datetime
import time

async def show_time():
    print(datetime.datetime.now().strftime(("%H:%M:%S")))

for i in range(5):
    asyncio.run(show_time())
    time.sleep(1)
