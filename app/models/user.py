from pydantic import BaseModel, Field


class User(BaseModel):
    username: str
    role: str = "customer"
    permissions: list[str] = Field(default_factory=list)
    is_active: bool = True


class InventoryItem(BaseModel):
    sku: str
    name: str
    price_cents: int = Field(ge=0)
    stock: int = Field(ge=0)
    version: int = Field(default=1, ge=1)


class ReserveRequest(BaseModel):
    quantity: int = Field(gt=0, le=1000)
    expected_version: int = Field(ge=1)


class CreateItemRequest(BaseModel):
    sku: str = Field(min_length=2, max_length=64, pattern=r"^[A-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=120)
    price_cents: int = Field(ge=0)
    stock: int = Field(ge=0)
