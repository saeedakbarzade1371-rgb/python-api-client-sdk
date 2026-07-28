"""Async client example."""

import asyncio

from api_client.async_client import AsyncApiClient


async def main():
    async with AsyncApiClient("https://api.example.com") as client:
        data = await client.get("/data")
        print(data)


asyncio.run(main())
