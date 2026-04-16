from scripts.utils.db_connections import get_mongo_client
import os
from dotenv import load_dotenv


load_dotenv()


def main():
    client = get_mongo_client()

    db_name = os.getenv("MONGO_DATABASE", "hybrid_retail_data_pipeline")
    db = client[db_name]

    print("MongoDB connection successful.")
    print(f"Database selected: {db_name}")
    print("Available collections:", db.list_collection_names())


if __name__ == "__main__":
    main()