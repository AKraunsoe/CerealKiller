from unicodedata import category

from pydantic import BaseModel, Field, field_validator

class Account(BaseModel):
    user_name: str = Field(min_length=1)
    email: str = Field(pattern=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    password: str = Field(min_length=8)

    def __init__(self, user_name: str, email: str, password: str, **data: object) -> None:
        super().__init__(user_name=user_name, email=email, password=password, **data)


class LoginBody(BaseModel):
    email: str = Field(pattern=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    password: str = Field(min_length=8)

    def __init__(self, email: str, password: str, **data: object) -> None:
        super().__init__(email=email, password=password, **data)


class CreateAccount(BaseModel):
    user_name: str = Field(min_length=1)
    email: str = Field(pattern=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    password: str = Field(min_length=8)

    def __init__(self, user_name: str, email: str, password: str, **data: object) -> None:
        super().__init__(user_name=user_name, email=email, password=password, **data)

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: str) -> str:
        if not (
            any(char.isdecimal() for char in password)
            and any(char.isupper() for char in password)
            and any(char.islower() for char in password)
            and any(category(char).startswith(("P", "S")) for char in password)
        ):
            raise ValueError(
                "Password must include a number, an uppercase letter, "
                "a lowercase letter, and a symbol."
            )
        return password
