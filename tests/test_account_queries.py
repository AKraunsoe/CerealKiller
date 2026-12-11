import os
import unittest
from asyncio import to_thread
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from bson import ObjectId

from cereal.account import CreateAccount, LoginBody
from cereal.mongo.account_queries import add_account, authenticate, password_hasher


class TestAccountQueries(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.password = "Oatmeal1!"
        cls.stored_hash = password_hasher.hash(cls.password)

    def setUp(self):
        self.email = "cereal@example.com"
        self.account_id = ObjectId()
        self.collection = MagicMock(update_one=AsyncMock(), find_one=AsyncMock())
        client = MagicMock()
        client.__aenter__.return_value = {"Cereal": {"accounts": self.collection}}
        self.enterContext(patch.dict(os.environ, {"MONGODB_URI": "mongodb://localhost:27017/"}))
        self.enterContext(
            patch("cereal.mongo.account_queries.AsyncMongoClient", return_value=client)
        )

    async def test_create_account_stores_hashed_password_and_returns_id(self):
        account = CreateAccount(user_name="Oats", email=self.email, password=self.password)
        self.collection.update_one.return_value = SimpleNamespace(upserted_id=self.account_id)

        self.assertEqual(await add_account(account), self.account_id)

        document = self.collection.update_one.await_args.args[1]["$setOnInsert"]
        self.assertNotEqual(document["password"], self.password)
        self.assertTrue(await to_thread(password_hasher.verify, self.password, document["password"]))
        self.assertEqual(document["user_name"], account.user_name)
        self.assertEqual(document["email"], self.email)
        self.collection.update_one.assert_awaited_once_with(
            {"email": self.email}, {"$setOnInsert": document}, upsert=True
        )

    async def test_create_account_returns_none_for_existing_email(self):
        account = CreateAccount(user_name="Oats", email=self.email, password=self.password)
        self.collection.update_one.return_value = SimpleNamespace(upserted_id=None)

        self.assertIsNone(await add_account(account))

    async def test_login_returns_id_for_correct_password(self):
        self.collection.find_one.return_value = {
            "_id": self.account_id,
            "password": self.stored_hash,
        }

        result = await authenticate(LoginBody(email=self.email, password=self.password))

        self.assertEqual(result, self.account_id)
        self.collection.find_one.assert_awaited_once_with({"email": self.email}, {"password": 1})

    async def test_login_rejects_wrong_password(self):
        self.collection.find_one.return_value = {
            "_id": self.account_id,
            "password": self.stored_hash,
        }

        self.assertIsNone(await authenticate(LoginBody(email=self.email, password="Wrong1!xx")))

    async def test_login_rejects_unknown_email(self):
        self.collection.find_one.return_value = None

        self.assertIsNone(await authenticate(LoginBody(email=self.email, password=self.password)))

    async def test_login_rejects_invalid_stored_hash(self):
        self.collection.find_one.return_value = {
            "_id": self.account_id,
            "password": "invalid hash",
        }

        self.assertIsNone(await authenticate(LoginBody(email=self.email, password=self.password)))
