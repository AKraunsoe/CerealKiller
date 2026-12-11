import os
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from bson import ObjectId
from fastapi import HTTPException
from pymongo import ReturnDocument

from cereal.cereal import Cereal, CerealImage
from cereal.mongo.cereal_queries import add_cereal, get_cereal_image, get_cereal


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
            projection={"image": 0},
            return_document=ReturnDocument.AFTER,
        )
        self.assertEqual(result, {"_id": str(cereal_id)})

class TestGetCereal(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.find = MagicMock()
        collection = MagicMock(find=self.find)
        client = MagicMock()
        client.__aenter__.return_value = {"Cereal": {"cereals": collection}}
        self.enterContext(patch.dict(os.environ, {"MONGODB_URI": "mongodb://localhost:27017/"}))
        self.enterContext(
            patch("cereal.mongo.cereal_queries.AsyncMongoClient", return_value=client)
        )
    async def test_get_cereal_success(self):
        cereal_id = ObjectId()
        cereal = {"_id": cereal_id, "name": "All-Bran"}
        self.find.return_value.to_list = AsyncMock(return_value=[cereal])

        result = await get_cereal(cereal_id)

        self.assertEqual(result, [{"_id": str(cereal_id), "name": "All-Bran"}])
        self.find.assert_called_once_with(
            {"_id": cereal_id}, projection={"image": 0}
        )

    async def test_get_cereal_with_filters(self):
        cereal_id = ObjectId()
        self.find.return_value.to_list = AsyncMock(
            return_value=[{"_id": cereal_id, "name": "All-Bran", "mfr": "K", "calories": 70}]
        )

        result = await get_cereal(filters=["mfr:eq:K", "calories:lte:100"])

        self.assertEqual(result, [
            {"_id": str(cereal_id), "name": "All-Bran", "mfr": "K", "calories": 70},
        ])
        self.find.assert_called_once_with(
            {"$and": [{"mfr": {"$eq": "K"}}, {"calories": {"$lte": 100}}]},
            projection={"image": 0},
        )

    async def test_invalid_filters_return_422_before_querying(self):
        cases = {
            "calories:100": "Use field:operator:value for each filter",
            "calories:between:100": "Unsupported filter operator: between",
            "unknown:eq:100": "Unknown cereal field: unknown",
            "calories:lte:many": "Invalid filter value for calories",
            "mfr:eq:X": "Invalid filter value for mfr",
            f"calories:eq:{2**63}": "Filter value for calories is out of range",
        }
        for expression, detail in cases.items():
            with self.subTest(expression=expression):
                with self.assertRaises(HTTPException) as error:
                    await get_cereal(filters=[expression])
                self.assertEqual(error.exception.status_code, 422)
                self.assertEqual(error.exception.detail, detail)
                self.find.assert_not_called()

class TestGetCerealImage(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.cereal_id = ObjectId()
        self.find_one = AsyncMock()
        collection = MagicMock(find_one=self.find_one)
        client = MagicMock()
        client.__aenter__.return_value = {"Cereal": {"cereals": collection}}
        self.enterContext(patch.dict(os.environ, {"MONGODB_URI": "mongodb://localhost:27017/"}))
        self.enterContext(
            patch("cereal.mongo.cereal_queries.AsyncMongoClient", return_value=client)
        )

    async def test_returns_stored_image(self):
        image = {
            "filename": "All-Bran.jpg",
            "content_type": "image/jpeg",
            "data": b"\xff\xd8",
        }
        self.find_one.return_value = {"image": image}

        result = await get_cereal_image(str(self.cereal_id))

        self.assertEqual(result, CerealImage(**image))
        self.find_one.assert_awaited_once_with(
            {"_id": self.cereal_id}, projection={"image": 1, "_id": 0}
        )

    async def test_returns_404_when_image_is_missing(self):
        for document in (None, {}, {"image": None}):
            with self.subTest(document=document):
                self.find_one.return_value = document
                with self.assertRaises(HTTPException) as error:
                    await get_cereal_image(str(self.cereal_id))
                self.assertEqual(error.exception.status_code, 404)

    async def test_returns_400_when_stored_image_is_invalid(self):
        self.find_one.return_value = {
            "image": {"filename": "All-Bran.jpg", "content_type": "text/plain", "data": b"test"}
        }
        with self.assertRaises(HTTPException) as error:
            await get_cereal_image(str(self.cereal_id))
        self.assertEqual(error.exception.status_code, 400)
