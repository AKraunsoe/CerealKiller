import os
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from bson import ObjectId
from pymongo import ReturnDocument

from cereal.cereal import Cereal
from cereal.mongo.cereal_queries import add_cereal


class TestAddCereal(unittest.IsolatedAsyncioTestCase):
    async def test_upserts_by_manufacturer_and_name(self):
        key = {"mfr": "K", "name": "All-Bran"}
        cereal_fields = {
            "type": "C",
            "calories": 70,
            "protein": 4,
            "fat": 1,
            "sodium": 260,
            "fiber": 9.0,
            "carbo": 7.0,
            "sugars": 5,
            "potass": 320,
            "vitamins": 25,
            "shelf": 3,
            "weight": 1.0,
            "cups": 0.33,
            "rating": 59.43,
        }
        cereal = Cereal.model_validate({**key, **cereal_fields})
        cereal_id = ObjectId()
        collection = MagicMock()
        collection.find_one_and_update = AsyncMock(return_value={"_id": cereal_id})
        client = MagicMock()
        client.__aenter__.return_value = {"Cereal": {"cereals": collection}}

        with (
            patch.dict(os.environ, {"MONGODB_URI": "mongodb://localhost:27017/"}),
            patch("cereal.mongo.cereal_queries.AsyncMongoClient", return_value=client),
        ):
            result = await add_cereal(cereal)

        collection.find_one_and_update.assert_awaited_once_with(
            key,
            {"$setOnInsert": cereal_fields},
            upsert=True,
            projection={"_id": 1},
            return_document=ReturnDocument.AFTER,
        )
        self.assertEqual(result, str(cereal_id))
