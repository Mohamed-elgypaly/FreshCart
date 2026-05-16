from fastapi import FastAPI, Depends
from app.core.config import settings
from app.api.deps import get_db
from app.models.base import Base
from app.db.session import engine

app = FastAPI(
    title="FreshCart API",
    description="High-Throughput Grocery E-commerce Backend",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

@app.on_event("startup")
async def startup():
    # In production, use Alembic. For this prototype, we ensure tables exist.
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "FreshCart"}

# Import routers and include them here...
