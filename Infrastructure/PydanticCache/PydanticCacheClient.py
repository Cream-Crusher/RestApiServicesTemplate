from pydantic_output_cache import PydanticOutputCache
from pydantic_output_cache.redis import RedisStorage

from Infrastructure.Redis.Client import async_redis_client

pydantic_cache = PydanticOutputCache(storage=RedisStorage(async_redis_client))
