import redis.asyncio as aioredis
import os

REDIS_URL = os.getenv("REDIS_URL")


if not REDIS_URL:
    raise ValueError("REDIS_URL is not set")

redis_client = aioredis.from_url(REDIS_URL, decode_responses=True)

async def get_redis():
    
    return redis_client