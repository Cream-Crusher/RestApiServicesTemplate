from pydantic import BaseModel, Field, field_validator


class GetUserByIdDTO(BaseModel):
    first_name: str
    last_name: str | None = None
    username: str | None = None


class BaseUserDTO(BaseModel):
    first_name: str
    last_name: str | None = Field(default=None, min_length=1)
    username: str | None = Field(default=None, min_length=1)

    @field_validator("last_name", "username", mode="before")
    @classmethod
    def validate_optional_string(cls, v):
        return v.strip() if v else None


class CreateUserDTO(BaseUserDTO): ...


class UpdateUserDTO(BaseUserDTO): ...
