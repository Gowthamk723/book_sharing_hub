from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

client = None
db = None

def get_database():
    return db

async def connect_to_mongo():
    global client, db
    client = AsyncIOMotorClient(settings.mongodb_uri)
    db = client.get_database() # defaults to database specified in URI

async def close_mongo_connection():
    global client
    if client:
        client.close()
