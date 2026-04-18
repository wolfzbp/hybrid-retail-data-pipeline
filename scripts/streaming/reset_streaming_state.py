import os

from dotenv import load_dotenv
from sqlalchemy import text

from scripts.utils.db_connections import get_mongo_collection, get_postgres_engine


load_dotenv()


def clear_postgres_streaming_tables(engine):
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE marts.kpi_event_funnel;"))
        conn.execute(text("TRUNCATE TABLE dwh.fact_events;"))
        conn.execute(text("TRUNCATE TABLE staging.stream_events_flat;"))


def clear_mongo_events():
    collection = get_mongo_collection()
    result = collection.delete_many({})
    return result.deleted_count


def main():
    print("Clearing PostgreSQL streaming-related tables...")
    engine = get_postgres_engine()
    clear_postgres_streaming_tables(engine)

    print("Clearing MongoDB raw events collection...")
    deleted_docs = clear_mongo_events()

    print(f"MongoDB documents deleted: {deleted_docs}")
    print("Streaming state reset completed successfully.")


if __name__ == "__main__":
    main()

