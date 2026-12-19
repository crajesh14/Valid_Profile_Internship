from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Literal


class UserCreate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: EmailStr
    phone_number: str = Field(pattern=r"^[0-9]{10}$")
    password: str = Field(min_length=8, max_length=128)

class UserUpdate(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: EmailStr
    phone_number: str = Field(pattern=r"^[0-9]{10}$")

class UserStatus(BaseModel):

    model_config = ConfigDict(extra="forbid")

    status: Literal["active", "inactive"]


    user = UserCreate(
        first_name="Rajesh",
        last_name="Chakali",
        email="rajesh123",
        phone_number="123",
        password="abc"
    )

    print(user.first_name)
    print(user.email)
    print(user.phone_number)