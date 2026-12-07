from contextlib import asynccontextmanager
from threading import Lock
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.auth import (
    check_permissions,
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.core.config import settings
from app.models.user import CreateItemRequest, InventoryItem, ReserveRequest, User

_store_lock = Lock()
_inventory: dict[str, InventoryItem] = {}
_users: dict[str, dict] = {}


def seed_default_data() -> None:
    with _store_lock:
        if not _users:
            _users["admin"] = {
                "password_hash": hash_password("admin-dev-pass"),
                "role": "admin",
                "permissions": ["inventory:read", "inventory:write", "orders:reserve"],
            }
            _users["buyer"] = {
                "password_hash": hash_password("buyer-dev-pass"),
                "role": "customer",
                "permissions": ["inventory:read", "orders:reserve"],
            }
        if not _inventory:
            _inventory["ORG-APPLE-01"] = InventoryItem(
                sku="ORG-APPLE-01",
                name="Organic Honeycrisp Apples (1kg)",
                price_cents=450,
                stock=25,
                version=1,
            )


@asynccontextmanager
async def lifespan(_app: FastAPI):
    seed_default_data()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="Inventory & Order API with JWT RBAC and Optimistic Concurrency Control",
    version="1.1.0",
    lifespan=lifespan,
)


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "FreshCart"}


@app.post("/api/auth/token")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    seed_default_data()
    record = _users.get(form_data.username)
    if not record or not verify_password(form_data.password, record["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(
        username=form_data.username,
        role=record["role"],
        permissions=record["permissions"],
    )
    return {"access_token": token, "token_type": "bearer"}


@app.get("/api/inventory", response_model=list[InventoryItem])
async def list_inventory():
    seed_default_data()
    return list(_inventory.values())


@app.post(
    "/api/inventory",
    response_model=InventoryItem,
    status_code=status.HTTP_201_CREATED,
)
async def create_inventory_item(
    body: CreateItemRequest,
    _user: User = Depends(check_permissions(["inventory:write"])),
):
    seed_default_data()
    with _store_lock:
        if body.sku in _inventory:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="SKU already exists")
        item = InventoryItem(
            sku=body.sku,
            name=body.name,
            price_cents=body.price_cents,
            stock=body.stock,
            version=1,
        )
        _inventory[body.sku] = item
        return item


@app.post("/api/inventory/{sku}/reserve", response_model=InventoryItem)
async def reserve_stock(
    sku: str,
    body: ReserveRequest,
    _user: User = Depends(check_permissions(["orders:reserve"])),
):
    seed_default_data()
    with _store_lock:
        current = _inventory.get(sku)
        if current is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="SKU not found")
        if current.version != body.expected_version:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Version conflict: expected {body.expected_version}, current is {current.version}",
            )
        if current.stock < body.quantity:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Insufficient stock available",
            )
        updated = current.model_copy(
            update={
                "stock": current.stock - body.quantity,
                "version": current.version + 1,
            }
        )
        _inventory[sku] = updated
        return updated


@app.get("/api/me", response_model=User)
async def read_current_user(current_user: User = Depends(get_current_user)):
    return current_user
