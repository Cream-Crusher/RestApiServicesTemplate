from sqlalchemy import delete

from Infrastructure.PydanticCache.PydanticCacheClient import pydantic_cache
from Services.TemplateApiServise.Application.Users.user_dtos import CreateUserDTO
from Services.TemplateApiServise.Domain.User import User
from Services.TemplateApiServise.Persistence.Database.DbContext import get_session


class UserCommandService:

    @pydantic_cache.invalidate_cache("users:all")
    async def create(self, new_user: CreateUserDTO) -> User:
        new_db_user = User(
            first_name=new_user.first_name,
            last_name=new_user.last_name,
            username=new_user.username,
        ).add()
        await get_session().flush()
        return new_db_user

    @pydantic_cache.invalidate_cache("users:all", "users:{user_id}")
    async def delete(self, user_id: int):
        return await get_session().execute(delete(User).where(User.id == user_id))


user_command_service = UserCommandService()
