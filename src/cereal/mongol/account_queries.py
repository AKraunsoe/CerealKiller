import os
from pymongo import AsyncMongoClient
from ..account import Account

async def add_account(account: Account) -> str:
    async with AsyncMongoClient(
        os.environ["MONGODB_URI"],
        serverSelectionTimeoutMS=5000,
    ) as client:
        collection = client["Cereal"]["accounts"]
        result = await collection.insert_one(account.model_dump(mode="json"))
        return str(result.inserted_id)
