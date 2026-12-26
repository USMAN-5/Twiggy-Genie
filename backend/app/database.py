from pymongo import MongoClient

from app.config import settings


client = MongoClient(
    settings.MONGODB_URI,
    serverSelectionTimeoutMS=5000
)

db = client[settings.MONGODB_DB]


def connect_db():
    client.admin.command("ping")
    print("MongoDB connected successfully!")


def close_db():
    client.close()


def get_database():
    return db
