"""Request bodies. Public registration never accepts role, role_id or status."""
from typing import Annotated
from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Profile(Input):
    first_name: Name
    last_name: Name
    email: EmailStr = Field(max_length=254)
    phone_number: str = Field(pattern=r"^[0-9]{10}$")


class Register(Profile):
    password: SecretStr = Field(min_length=8, max_length=128)


class Login(Input):
    email: EmailStr = Field(max_length=254)
    password: SecretStr = Field(min_length=1, max_length=128)


class SessionToken(Input):
    refresh_token: SecretStr = Field(max_length=4096)
