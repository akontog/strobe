import asyncio

async def one():
    x = 1
    while True:
        print(x)
        await asyncio.sleep(1)
        x = x + 2

async def two():
    x = 0
    while True:
        print(x)
        await asyncio.sleep(2)
        x = x + 2
    
async def upper():
#    await asyncio.gather(one(),two())
    asyncio.create_task(one())
    asyncio.create_task(two())
    await asyncio.sleep(5)

asyncio.run(upper())