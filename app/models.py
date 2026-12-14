from pydantic import BaseModel, ConfigDict, Field


class ItemCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(default="", max_length=500)
    price: float = Field(ge=0)


class ItemRead(ItemCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
