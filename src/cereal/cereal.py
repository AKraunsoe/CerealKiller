from pydantic import BaseModel, Field
from enum import Enum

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

class Cereal(BaseModel):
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
