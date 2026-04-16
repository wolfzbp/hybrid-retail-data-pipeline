import json
import os
import random
import time
from datetime import datetime, UTC
from uuid import uuid4

import pandas as pd
from dotenv import load_dotenv
from kafka import KafkaProducer
from sqlalchemy import text

from scripts.utils.db_connections import get_postgres_engine


load_dotenv()
random.seed(42)

EVENT_TYPES = [
    "product_view",
    "add_to_cart",
    "purchase_started",
    "payment_completed"
]

CHANNELS = ["web", "mobile", "store"]
DEVICE_TYPES = ["mobile", "desktop", "tablet"]
PAYMENT_METHODS = ["credit_card", "debit_card", "cash", "transfer"]


def get_reference_data():
    engine = get_postgres_engine()

    with engine.connect() as conn:
        customers = pd.read_sql(
            text("SELECT customer_id FROM oltp.customers"),
            conn
        )
        products = pd.read_sql(
            text("SELECT product_id, price FROM oltp.products"),
            conn
        )

    return customers, products


def build_event(customers_df, products_df):
    customer_id = int(customers_df.sample(1).iloc[0]["customer_id"])
    product_row = products_df.sample(1).iloc[0]

    product_id = int(product_row["product_id"])
    product_price = float(product_row["price"])

    event_type = random.choice(EVENT_TYPES)
    session_id = f"sess_{uuid4().hex[:12]}"
    channel = random.choice(CHANNELS)
    device_type = random.choice(DEVICE_TYPES)

    metadata = {
        "payment_method": None,
        "amount": None
    }

    if event_type == "payment_completed":
        quantity = random.randint(1, 4)
        amount = round(product_price * quantity, 2)
        metadata["payment_method"] = random.choice(PAYMENT_METHODS)
        metadata["amount"] = amount

    event = {
        "event_id": f"evt_{uuid4().hex}",
        "event_type": event_type,
        "event_timestamp": datetime.now(UTC).isoformat(),
        "customer_id": customer_id,
        "product_id": product_id,
        "session_id": session_id,
        "channel": channel,
        "device_type": device_type,
        "metadata": metadata
    }

    return event


def get_kafka_producer():
    bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

    producer = KafkaProducer(
        bootstrap_servers=bootstrap_servers,
        value_serializer=lambda value: json.dumps(value).encode("utf-8")
    )
    return producer


def main():
    topic_name = os.getenv("KAFKA_TOPIC_CUSTOMER_EVENTS", "customer_events")

    print("Loading reference data from PostgreSQL...")
    customers_df, products_df = get_reference_data()

    print("Connecting to Kafka...")
    producer = get_kafka_producer()

    print(f"Sending events to topic: {topic_name}")
    for i in range(20):
        event = build_event(customers_df, products_df)
        producer.send(topic_name, value=event)
        print(f"Event {i + 1}: {event}")
        time.sleep(1)

    producer.flush()
    print("Streaming producer finished successfully.")


if __name__ == "__main__":
    main()