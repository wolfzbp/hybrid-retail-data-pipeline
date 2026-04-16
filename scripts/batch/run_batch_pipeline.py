from pathlib import Path
import pandas as pd
from sqlalchemy import text
from scripts.utils.db_connections import get_postgres_engine


BASE_PATH = Path("data/data_lake/raw/batch")


def load_csv_files():
    customers = pd.read_csv(BASE_PATH / "customers.csv", parse_dates=["created_at"])
    products = pd.read_csv(BASE_PATH / "products.csv", parse_dates=["created_at"])
    sales = pd.read_csv(BASE_PATH / "sales_history.csv", parse_dates=["sale_timestamp"])

    return customers, products, sales


def validate_data(customers, products, sales):
    if customers["customer_id"].isnull().any():
        raise ValueError("customers.csv has null customer_id values")

    if products["product_id"].isnull().any():
        raise ValueError("products.csv has null product_id values")

    if sales["sale_id"].isnull().any():
        raise ValueError("sales_history.csv has null sale_id values")

    if (products["price"] <= 0).any():
        raise ValueError("products.csv has non-positive prices")

    if (sales["quantity"] <= 0).any():
        raise ValueError("sales_history.csv has non-positive quantity values")

    if (sales["unit_price"] <= 0).any():
        raise ValueError("sales_history.csv has non-positive unit_price values")

    if customers["customer_id"].duplicated().any():
        raise ValueError("customers.csv has duplicated customer_id values")

    if products["product_id"].duplicated().any():
        raise ValueError("products.csv has duplicated product_id values")

    if sales["sale_id"].duplicated().any():
        raise ValueError("sales_history.csv has duplicated sale_id values")


def load_to_staging(engine, customers, products, sales):
    customers.to_sql("raw_customers", engine, schema="staging", if_exists="replace", index=False)
    products.to_sql("raw_products", engine, schema="staging", if_exists="replace", index=False)
    sales.to_sql("raw_sales", engine, schema="staging", if_exists="replace", index=False)


def load_to_oltp(engine):
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE oltp.sales RESTART IDENTITY CASCADE;"))
        conn.execute(text("TRUNCATE TABLE oltp.customers RESTART IDENTITY CASCADE;"))
        conn.execute(text("TRUNCATE TABLE oltp.products RESTART IDENTITY CASCADE;"))

        conn.execute(text("""
            INSERT INTO oltp.customers (customer_id, first_name, last_name, email, city, country, created_at)
            SELECT customer_id, first_name, last_name, email, city, country, created_at
            FROM staging.raw_customers;
        """))

        conn.execute(text("""
            INSERT INTO oltp.products (product_id, product_name, category, price, brand, stock, created_at)
            SELECT product_id, product_name, category, price, brand, stock, created_at
            FROM staging.raw_products;
        """))

        conn.execute(text("""
            INSERT INTO oltp.sales (sale_id, customer_id, product_id, quantity, unit_price, total_amount, payment_method, sale_timestamp, channel)
            SELECT sale_id, customer_id, product_id, quantity, unit_price, total_amount, payment_method, sale_timestamp, channel
            FROM staging.raw_sales;
        """))


def load_to_dwh(engine):
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE dwh.fact_sales CASCADE;"))
        conn.execute(text("TRUNCATE TABLE dwh.dim_customers CASCADE;"))
        conn.execute(text("TRUNCATE TABLE dwh.dim_products CASCADE;"))

        conn.execute(text("""
            INSERT INTO dwh.dim_customers (customer_id, full_name, email, city, country, signup_date)
            SELECT
                customer_id,
                first_name || ' ' || last_name AS full_name,
                email,
                city,
                country,
                CAST(created_at AS DATE) AS signup_date
            FROM oltp.customers;
        """))

        conn.execute(text("""
            INSERT INTO dwh.dim_products (product_id, product_name, category, brand, price)
            SELECT
                product_id,
                product_name,
                category,
                brand,
                price
            FROM oltp.products;
        """))

        conn.execute(text("""
            INSERT INTO dwh.fact_sales (
                sale_id, customer_id, product_id, quantity, unit_price, total_amount,
                payment_method, sale_timestamp, sale_date, sale_hour, channel
            )
            SELECT
                sale_id,
                customer_id,
                product_id,
                quantity,
                unit_price,
                total_amount,
                payment_method,
                sale_timestamp,
                CAST(sale_timestamp AS DATE) AS sale_date,
                EXTRACT(HOUR FROM sale_timestamp)::INT AS sale_hour,
                channel
            FROM oltp.sales;
        """))


def build_marts(engine):
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE marts.kpi_sales_by_hour;"))
        conn.execute(text("TRUNCATE TABLE marts.kpi_top_products;"))

        conn.execute(text("""
            INSERT INTO marts.kpi_sales_by_hour (sale_date, sale_hour, total_sales, transactions, units_sold)
            SELECT
                sale_date,
                sale_hour,
                SUM(total_amount) AS total_sales,
                COUNT(*) AS transactions,
                SUM(quantity) AS units_sold
            FROM dwh.fact_sales
            GROUP BY sale_date, sale_hour
            ORDER BY sale_date, sale_hour;
        """))

        conn.execute(text("""
            INSERT INTO marts.kpi_top_products (product_id, product_name, category, units_sold, revenue)
            SELECT
                p.product_id,
                p.product_name,
                p.category,
                SUM(f.quantity) AS units_sold,
                SUM(f.total_amount) AS revenue
            FROM dwh.fact_sales f
            JOIN dwh.dim_products p
              ON f.product_id = p.product_id
            GROUP BY p.product_id, p.product_name, p.category
            ORDER BY revenue DESC;
        """))


def main():
    print("Loading CSV files...")
    customers, products, sales = load_csv_files()

    print("Validating data...")
    validate_data(customers, products, sales)

    engine = get_postgres_engine()

    print("Loading data into staging...")
    load_to_staging(engine, customers, products, sales)

    print("Loading data into OLTP...")
    load_to_oltp(engine)

    print("Loading data into DWH...")
    load_to_dwh(engine)

    print("Building marts...")
    build_marts(engine)

    print("Batch pipeline finished successfully.")


if __name__ == "__main__":
    main()