from collections.abc import Iterable
from contextlib import suppress
from functools import lru_cache
from typing import Any, overload

from pydantic import BaseModel, SerializeAsAny, TypeAdapter, ValidationError
from redis.asyncio import Redis
from redis.exceptions import ConnectionError

from Infrastructure.Redis.Client import async_redis_client

_list_adapter = TypeAdapter(list[SerializeAsAny[BaseModel]])


@lru_cache
def _get_adapter[T](model_type: type[T]) -> TypeAdapter[T]:
    return TypeAdapter(model_type)


class ModelCacheService:

    def __init__(self, cache: Redis):
        self.cache = cache

    async def get[T](self, key: str, callback: type[T]) -> T | None:
        with suppress(ConnectionError, ValidationError):
            cached_model = await self.cache.get(key)
            if cached_model is not None:
                return _get_adapter(callback).validate_json(cached_model)

        return None

    async def set(self, key: str, models: BaseModel | Iterable[BaseModel], ex: int | None = 300, **kw: Any) -> None:
        if isinstance(models, BaseModel):
            value = _get_adapter(type(models)).dump_json(models)
        else:
            items = models if isinstance(models, list) else list(models)
            if not items:
                return
            value = _list_adapter.dump_json(items)

        with suppress(ConnectionError):
            await self.cache.set(name=key, value=value, ex=ex, **kw)

    @overload
    async def delete(self, keys: str) -> None: ...  # type: ignore

    @overload
    async def delete(self, keys: Iterable[str]) -> None: ...  # type: ignore

    async def delete(self, keys: Iterable[str] | str):
        """
        delete cache model by key

        :param keys: key of model
        """
        with suppress(ConnectionError):
            if isinstance(keys, str):
                await self.cache.delete(keys)
            else:
                await self.cache.delete(*keys)

    async def delete_by_pattern(self, pattern: str) -> None:
        cursor = 0
        with suppress(ConnectionError):
            for _ in range(100):
                cursor, keys = await self.cache.scan(
                    cursor=cursor,
                    match=pattern,
                    count=1000,
                )

                if keys:
                    await self.cache.unlink(*keys)

                if cursor == 0:
                    break


model_cache_service = ModelCacheService(cache=async_redis_client)
