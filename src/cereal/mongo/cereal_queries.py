import os
from bson import ObjectId
from pymongo import AsyncMongoClient, ReturnDocument
from ..cereal import Cereal, RemoveCereal
from fastapi import HTTPException
from pydantic import TypeAdapter, ValidationError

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

async def get_cereal(id: ObjectId | None = None, filters: list[str] | None = None) -> list[dict[str, object]]:

    query = {} if id is None else {"_id": id}
    conditions = []
    for expression in filters or []:
        parts = expression.split(":", 2)
        if len(parts) != 3:
            raise HTTPException(status_code=422, detail="Use field:operator:value for each filter")
        field, operator, raw_value = parts
        if operator not in {"eq", "ne", "lt", "lte", "gt", "gte"}:
            raise HTTPException(status_code=422, detail=f"Unsupported filter operator: {operator}")
        else:
            model_field = Cereal.model_fields.get(field)
            if model_field is None:
                raise HTTPException(status_code=422, detail=f"Unknown cereal field: {field}")
            adapter = TypeAdapter(model_field.annotation)
            try:
                value = adapter.dump_python(adapter.validate_python(raw_value), mode="json")
            except ValidationError as error:
                raise HTTPException(status_code=422, detail=f"Invalid filter value for {field}") from error
            if isinstance(value, int) and not -(2**63) <= value < 2**63:
                raise HTTPException(status_code=422, detail=f"Filter value for {field} is out of range")

        conditions.append({field: {f"${operator}": value}})

    if conditions:
        query["$and"] = conditions
    async with AsyncMongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=5000) as client:
        collection = client["Cereal"]["cereals"]
        cereals = await collection.find(query).to_list()
        for cereal in cereals:
            cereal["_id"] = str(cereal["_id"])
        return cereals

async def delete_cereal(body: RemoveCereal) -> int:
    async with AsyncMongoClient(
        os.environ["MONGODB_URI"],
        serverSelectionTimeoutMS=5000,
    ) as client:
        collection = client["Cereal"]["cereals"]
        if body.id is not None:
            query = {"_id": ObjectId(body.id)}
        else:
            query = body.model_dump(mode="json", include={"name", "mfr"})
        result = await collection.delete_one(query)
        return result.deleted_count
