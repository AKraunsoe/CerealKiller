import unittest
from pydantic import ValidationError
from cereal.cereal import Cereal

class TestCereal(unittest.TestCase):
    def test_rejects_negative_calories(self):
        with self.assertRaises(ValidationError) as error:
            Cereal.model_validate({"name": "All-Bran", "mfr": "K", "calories": -1})

        self.assertIn(
            ("calories", "greater_than_equal"),
            [(issue["loc"][0], issue["type"]) for issue in error.exception.errors()],
        )
