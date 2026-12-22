import json
from unittest.mock import AsyncMock

import pytest
from redis.exceptions import ConnectionError

from Services.TemplateApiServise.Application.common.ModelCacheService import ModelCacheService
from Services.TemplateApiServise.Application.Users.user_dtos import GetUserByIdDTO

pytestmark = pytest.mark.asyncio


async def test_single_dto_round_trip():
    redis = AsyncMock()
    cache = ModelCacheService(redis)
    user = GetUserByIdDTO(first_name="Иван")

    await cache.set("users:1", user)

    payload = redis.set.await_args.kwargs["value"]
    assert json.loads(payload) == user.model_dump(mode="json")
    redis.set.assert_awaited_once_with(name="users:1", value=payload, ex=300)
    redis.get.return_value = payload.decode()
    assert await cache.get("users:1", GetUserByIdDTO) == user


async def test_list_is_stored_as_json_objects():
    redis = AsyncMock()
    cache = ModelCacheService(redis)
    users = [GetUserByIdDTO(first_name="Иван"), GetUserByIdDTO(first_name='Анна "Аня"', username="anna")]

    await cache.set("users:all", users, ex=60, nx=True)

    payload = redis.set.await_args.kwargs["value"]
    assert json.loads(payload) == [user.model_dump(mode="json") for user in users]
    redis.set.assert_awaited_once_with(name="users:all", value=payload, ex=60, nx=True)
    redis.get.return_value = payload
    assert await cache.get("users:all", list[GetUserByIdDTO]) == users


async def test_empty_list_is_not_cached():
    redis = AsyncMock()
    cache = ModelCacheService(redis)

    await cache.set("users:all", [])

    redis.set.assert_not_awaited()


@pytest.mark.parametrize("payload", [None, "invalid json", "[{}]"])
async def test_missing_or_invalid_payload_is_a_cache_miss(payload):
    redis = AsyncMock()
    redis.get.return_value = payload

    assert await ModelCacheService(redis).get("users:all", list[GetUserByIdDTO]) is None


async def test_cache_is_optional_on_connection_error():
    redis = AsyncMock()
    redis.get.side_effect = redis.set.side_effect = ConnectionError()
    cache = ModelCacheService(redis)

    await cache.set("users:1", GetUserByIdDTO(first_name="Иван"))
    assert await cache.get("users:1", GetUserByIdDTO) is None
