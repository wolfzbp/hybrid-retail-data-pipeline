from sqlalchemy import text

from scripts.utils.db_connections import get_postgres_engine


def load_fact_events(engine):
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE dwh.fact_events;"))

        conn.execute(text("""
            INSERT INTO dwh.fact_events (
                event_id,
                event_type,
                event_timestamp,
                event_date,
                event_hour,
                customer_id,
                product_id,
                session_id,
                channel,
                device_type,
                payment_method,
                amount
            )
            SELECT
                event_id,
                event_type,
                event_timestamp,
                CAST(event_timestamp AS DATE) AS event_date,
                EXTRACT(HOUR FROM event_timestamp)::INT AS event_hour,
                customer_id,
                product_id,
                session_id,
                channel,
                device_type,
                payment_method,
                amount
            FROM staging.stream_events_flat;
        """))


def build_event_funnel(engine):
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE marts.kpi_event_funnel;"))

        conn.execute(text("""
            INSERT INTO marts.kpi_event_funnel (
                event_date,
                product_views,
                add_to_cart,
                purchases_started,
                payments_completed,
                conversion_rate
            )
            SELECT
                event_date,
                SUM(CASE WHEN event_type = 'product_view' THEN 1 ELSE 0 END) AS product_views,
                SUM(CASE WHEN event_type = 'add_to_cart' THEN 1 ELSE 0 END) AS add_to_cart,
                SUM(CASE WHEN event_type = 'purchase_started' THEN 1 ELSE 0 END) AS purchases_started,
                SUM(CASE WHEN event_type = 'payment_completed' THEN 1 ELSE 0 END) AS payments_completed,
                CASE
                    WHEN SUM(CASE WHEN event_type = 'product_view' THEN 1 ELSE 0 END) = 0 THEN 0
                    ELSE ROUND(
                        SUM(CASE WHEN event_type = 'payment_completed' THEN 1 ELSE 0 END)::numeric
                        /
                        SUM(CASE WHEN event_type = 'product_view' THEN 1 ELSE 0 END)::numeric,
                        4
                    )
                END AS conversion_rate
            FROM dwh.fact_events
            GROUP BY event_date
            ORDER BY event_date;
        """))


def main():
    engine = get_postgres_engine()

    print("Loading fact_events from staging...")
    load_fact_events(engine)

    print("Building KPI event funnel...")
    build_event_funnel(engine)

    print("Streaming transformations finished successfully.")


if __name__ == "__main__":
    main()