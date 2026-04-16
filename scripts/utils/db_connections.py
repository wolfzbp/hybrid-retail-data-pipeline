import os
from sqlalchemy import create_engine
from dotenv import load_dotenv
from pymongo import MongoClient


load_dotenv()


def get_postgres_engine():
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    database = os.getenv("POSTGRES_DB", "retail_db")
    user = os.getenv("POSTGRES_USER", "admin")
    password = os.getenv("POSTGRES_PASSWORD", "admin123")

    connection_string = (
        f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}"
    )

    engine = create_engine(connection_string)
    return engine


def get_mongo_client():
    mongo_uri = os.getenv("MONGO_URI")
    if not mongo_uri:
        raise ValueError("MONGO_URI is not set in the environment variables")

    return MongoClient(mongo_uri)


def get_mongo_collection():
    client = get_mongo_client()
    database_name = os.getenv("MONGO_DATABASE", "hybrid_retail_data_pipeline")
    collection_name = os.getenv("MONGO_COLLECTION_EVENTS", "customer_events")

    db = client[database_name]
    collection = db[collection_name]
    return collection