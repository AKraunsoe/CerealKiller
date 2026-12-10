import email
import os
from smtplib import SMTPServerDisconnected
from pymongo import AsyncMongoClient, ReturnDocument
from ..account import Account, CreateAccount, LoginBody
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError
from asyncio import to_thread
from bson import ObjectId

password_hasher = PasswordHash.recommended()

async def add_account(account: CreateAccount) -> ObjectId | None:
    async with AsyncMongoClient(
        os.environ["MONGODB_URI"],
        serverSelectionTimeoutMS=5000,
    ) as client:
        collection = client["Cereal"]["accounts"]
        save_account = Account(email=account.email, user_name=account.user_name, password=await to_thread(password_hasher.hash, account.password))
        document = save_account.model_dump(mode="json")
        result = await collection.update_one(
            {"email": account.email},
            {"$setOnInsert": document},
            upsert=True,
        )
        if result.upserted_id is None:
            return None
        return result.upserted_id

async def authenticate(body: LoginBody) -> ObjectId | None:
    async with AsyncMongoClient(
        os.environ["MONGODB_URI"],
        serverSelectionTimeoutMS=5000,
    ) as client:
        account = await client["Cereal"]["accounts"].find_one({"email": body.email}, {"password": 1})
        if not account:
            return None
        stored_hash = account.get("password")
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
