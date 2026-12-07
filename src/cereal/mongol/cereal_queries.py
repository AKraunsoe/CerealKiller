import os
from pymongo import AsyncMongoClient
from ..cereal import Cereal

async def add_cereal(cereal: Cereal) -> str:
    async with AsyncMongoClient(
        os.environ["MONGODB_URI"],
        serverSelectionTimeoutMS=5000,
    ) as client:
        collection = client["Cereal"]["cereals"]
        result = await collection.insert_one(cereal.model_dump(mode="json"))
        return str(result.inserted_id)
