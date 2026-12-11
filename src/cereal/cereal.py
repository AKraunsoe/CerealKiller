from pydantic import BaseModel, Field, model_validator
from typing import Literal
from enum import Enum
from bson import ObjectId

class cereal_type(Enum):
    Cold = "C"
    Hot = "H"

class manufacturer(Enum):
    American_Home_Food_Products = "A"
    General_Mills = "G"
    Kelloggs = "K"
    Nabisco = "N"
    Post = "P"
    Quaker_Oats = "Q"
    Ralston_Purina = "R"

class CerealBody(BaseModel):
    id: str | None = Field(default=None, pattern=r"^[0-9a-fA-F]{24}$")
    name: str = Field(min_length=1)
    mfr: manufacturer = Field(description="The Manufacturer of the Cereal, expecting 1 letter")
    type: cereal_type = Field(description="The type of the Cereal (H)ot or (C)old")
    calories: int = Field(ge=0)
    protein: int = Field(ge=0)
    fat: int = Field(ge=0)
    sodium: int = Field(ge=0)
    fiber: float = Field(ge=0)
    carbo: float = Field(ge=0)
    sugars: int = Field(ge=0)
    potass: int = Field(ge=0)
    vitamins: int = Field(ge=0)
    shelf: int = Field(ge=0)
    weight: float = Field(ge=0)
    cups: float = Field(ge=0)
    rating: float = Field(ge=0)

class CerealImage(BaseModel):
    filename: str
    content_type: Literal["image/jpeg", "image/png"]
    data: bytes

class Cereal(CerealBody):
    image: CerealImage | None = None

class RemoveCereal(BaseModel):
    id: str | None = None
    name: str | None = Field(default=None, min_length=1)
    mfr: manufacturer | None = None

    @model_validator(mode="after")
    def validate_identifier(self) -> "RemoveCereal":
        if self.id is not None:
            if self.name is not None or self.mfr is not None:
                raise ValueError("Provide either id or both name and mfr")
            if not ObjectId.is_valid(self.id):
                raise ValueError("id must be a valid MongoDB ObjectId")
        elif self.name is None or self.mfr is None:
            raise ValueError("Provide either id or both name and mfr")

        return self
