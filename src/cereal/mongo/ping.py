import os
from pymongo import AsyncMongoClient

async def ping():

    try:
        async with AsyncMongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=5000) as client:
            await client.admin.command("ping")
            print("Connected to MongoDB")

            await client.close()

    except Exception as e:
        raise Exception(
            "The following error occurred: ", e)
