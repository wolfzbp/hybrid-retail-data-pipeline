import json
import os

from dotenv import load_dotenv
from kafka import KafkaConsumer
from sqlalchemy import text

from scripts.utils.db_connections import get_mongo_collection, get_postgres_engine


load_dotenv()


def get_kafka_consumer():
    bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    topic_name = os.getenv("KAFKA_TOPIC_CUSTOMER_EVENTS", "customer_events")

    consumer = KafkaConsumer(
        topic_name,
        bootstrap_servers=bootstrap_servers,
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        value_deserializer=lambda x: json.loads(x.decode("utf-8"))
    )
    return consumer


def flatten_event(event):
    metadata = event.get("metadata", {})

    return {
        "event_id": event.get("event_id"),
        "event_type": event.get("event_type"),
        "event_timestamp": event.get("event_timestamp"),
        "customer_id": event.get("customer_id"),
        "product_id": event.get("product_id"),
        "session_id": event.get("session_id"),
        "channel": event.get("channel"),
        "device_type": event.get("device_type"),
        "payment_method": metadata.get("payment_method"),
        "amount": metadata.get("amount")
    }


def insert_into_postgres(engine, flat_event):
    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO staging.stream_events_flat (
                event_id, event_type, event_timestamp, customer_id, product_id,
                session_id, channel, device_type, payment_method, amount
            )
            VALUES (
                :event_id, :event_type, :event_timestamp, :customer_id, :product_id,
                :session_id, :channel, :device_type, :payment_method, :amount
            )
            ON CONFLICT (event_id) DO NOTHING;
        """), flat_event)


def main():
    print("Connecting to Kafka...")
    consumer = get_kafka_consumer()

    print("Connecting to MongoDB...")
    mongo_collection = get_mongo_collection()

    print("Connecting to PostgreSQL...")
    engine = get_postgres_engine()

    print("Consumer started. Waiting for events...\n")

    for message in consumer:
        event = message.value

        print("Received event:", event)

        # 1. Guardar en MongoDB (JSON completo)
        mongo_collection.insert_one(event)

        # 2. Aplanar para PostgreSQL
        flat_event = flatten_event(event)

        # 3. Insertar en staging
        insert_into_postgres(engine, flat_event)


if __name__ == "__main__":
    main()