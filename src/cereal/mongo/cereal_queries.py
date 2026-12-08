import os
from bson import ObjectId
from pymongo import AsyncMongoClient, ReturnDocument
from ..cereal import Cereal

async def add_cereal(cereal: Cereal) -> str:
    async with AsyncMongoClient(
        os.environ["MONGODB_URI"],
        serverSelectionTimeoutMS=5000,
    ) as client:
        collection = client["Cereal"]["cereals"]
        document = cereal.model_dump(mode="json")
        key = {"mfr": document.pop("mfr"), "name": document.pop("name")}
        result = await collection.find_one_and_update(
            key,
            {"$setOnInsert": document},
            upsert=True,
            projection={"_id": 1},
            return_document=ReturnDocument.AFTER,
        )
        return str(result["_id"])

async def get_cereal(id: ObjectId | None = None) -> list[dict[str, object]]:
    query = {} if id is None else {"_id": id}
    async with AsyncMongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=5000) as client:
        collection = client["Cereal"]["cereals"]
        cereals = await collection.find(query).to_list()
        for cereal in cereals:
            cereal["_id"] = str(cereal["_id"])
        return cereals
