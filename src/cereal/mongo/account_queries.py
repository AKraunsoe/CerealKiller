import email
import os
from pymongo import AsyncMongoClient, ReturnDocument
from ..account import Account, CreateAccount, LoginBody
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError
from asyncio import to_thread
from bson import ObjectId

password_hasher = PasswordHash.recommended()

async def add_account(account: CreateAccount) -> str:
    async with AsyncMongoClient(
        os.environ["MONGODB_URI"],
        serverSelectionTimeoutMS=5000,
    ) as client:
        collection = client["Cereal"]["accounts"]
        save_account = Account(email=account.email, user_name=account.user_name, password=await to_thread(password_hasher.hash, account.password))
        document = save_account.model_dump(mode="json")
        key = {"email": document.pop("email")}
        result = await collection.find_one_and_update(
            key,
            {"$setOnInsert": document},
            upsert=True,
            projection={"_id": 1},
            return_document=ReturnDocument.AFTER,
        )
        return str(result["_id"])

async def authenticate(body: LoginBody) -> ObjectId | None:
    async with AsyncMongoClient(
        os.environ["MONGODB_URI"],
        serverSelectionTimeoutMS=5000,
    ) as client:
        account = await client["Cereal"]["accounts"].find_one({"email": body.email}, {"password": 1})
        stored_hash = account.get("password") if account else None
        try:
            password_matches = await to_thread(
                password_hasher.verify,
                body.password,
                stored_hash,
            )
        except UnknownHashError:
            return None
        if account is None or stored_hash is None or not password_matches:
            return None

        return account["_id"]
