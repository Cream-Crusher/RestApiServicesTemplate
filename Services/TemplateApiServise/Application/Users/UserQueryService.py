from Infrastructure.PydanticCache.PydanticCacheClient import pydantic_cache
from Services.TemplateApiServise.Application.common.exceptions.ModelNotFound import ModelNotFound
from Services.TemplateApiServise.Application.Users.user_dtos import GetUserByIdDTO
from Services.TemplateApiServise.Domain.User import User


class UserQueryService:

    @pydantic_cache.cached("users:{user_id}")
    async def get_by_id(self, user_id: int) -> GetUserByIdDTO:
        user = await User.select().where(User.id == user_id).one_or_raise(ModelNotFound(User))
        return GetUserByIdDTO.model_validate(user, from_attributes=True)


user_query_service = UserQueryService()
