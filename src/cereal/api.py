# src/cereal/api.py
from fastapi import APIRouter, FastAPI

app = FastAPI(title="Cereal API")
cereal = APIRouter(prefix="/cereal", tags=["Cereal"])

@cereal.get("/")
async def root() -> dict[str, str]:
    return {"message": "Api works"}

app.include_router(cereal)
