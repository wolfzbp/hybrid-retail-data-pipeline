from pathlib import Path
from datetime import datetime, timedelta
import random

import numpy as np
import pandas as pd
from faker import Faker


fake = Faker("es_ES")
random.seed(42)
np.random.seed(42)

BASE_PATH = Path("data/data_lake/raw/batch")
BASE_PATH.mkdir(parents=True, exist_ok=True)

N_CUSTOMERS = 300
N_PRODUCTS = 200
N_SALES = 2000

PROVINCIAS_CIUDADES = {
    "Pichincha": ["Quito", "Cayambe", "Rumiñahui"],
    "Guayas": ["Guayaquil", "Durán", "Samborondón"],
    "Azuay": ["Cuenca", "Gualaceo"],
    "Manabí": ["Manta", "Portoviejo"],
    "Tungurahua": ["Ambato", "Baños"],
    "El Oro": ["Machala", "Santa Rosa"]
}

CATEGORIES = {
    "Electronics": ["Audio", "Computing", "Mobile"],
    "Home": ["Kitchen", "Decoration", "Furniture"],
    "Sports": ["Fitness", "Outdoor", "Accessories"],
    "Fashion": ["Clothing", "Shoes", "Accessories"],
    "Office": ["Stationery", "Furniture", "Technology"]
}

BRANDS = [
    "Samsung", "LG", "Sony", "Xiaomi", "HP", "Lenovo",
    "Ikea", "Nike", "Adidas", "Mabe", "Whirlpool", "Generic"
]

PAYMENT_METHODS = ["credit_card", "debit_card", "cash", "transfer"]
CHANNELS = ["web", "mobile", "store"]


def generate_customers(n_customers: int) -> pd.DataFrame:
    customers = []

    for customer_id in range(1, n_customers + 1):
        provincia = random.choice(list(PROVINCIAS_CIUDADES.keys()))
        city = random.choice(PROVINCIAS_CIUDADES[provincia])

        created_at = fake.date_time_between(
            start_date="-3y",
            end_date="now"
        )

        customers.append({
            "customer_id": customer_id,
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "email": fake.unique.email(),
            "city": city,
            "country": "Ecuador",
            "created_at": created_at
        })

    return pd.DataFrame(customers)


def generate_products(n_products: int) -> pd.DataFrame:
    products = []

    for product_id in range(101, 101 + n_products):
        category = random.choice(list(CATEGORIES.keys()))
        _subcategory = random.choice(CATEGORIES[category])
        brand = random.choice(BRANDS)

        price = round(random.uniform(8, 1500), 2)
        stock = random.randint(0, 300)
        created_at = fake.date_time_between(
            start_date="-2y",
            end_date="now"
        )

        products.append({
            "product_id": product_id,
            "product_name": f"{fake.word().capitalize()} {fake.word().capitalize()}",
            "category": category,
            "price": price,
            "brand": brand,
            "stock": stock,
            "created_at": created_at
        })

    return pd.DataFrame(products)


def generate_sales(
    customers_df: pd.DataFrame,
    products_df: pd.DataFrame,
    n_sales: int
) -> pd.DataFrame:
    sales = []

    customer_ids = customers_df["customer_id"].tolist()
    product_ids = products_df["product_id"].tolist()

    product_price_lookup = products_df.set_index("product_id")["price"].to_dict()

    start_date = datetime(2025, 1, 1)
    end_date = datetime(2026, 3, 31, 23, 59, 59)
    total_seconds = int((end_date - start_date).total_seconds())

    for sale_id in range(1001, 1001 + n_sales):
        customer_id = random.choice(customer_ids)
        product_id = random.choice(product_ids)

        quantity = random.randint(1, 8)

        base_price = float(product_price_lookup[product_id])
        variation = random.uniform(0.90, 1.05)
        unit_price = round(base_price * variation, 2)

        total_amount = round(quantity * unit_price, 2)

        sale_timestamp = start_date + timedelta(
            seconds=random.randint(0, total_seconds)
        )

        sales.append({
            "sale_id": sale_id,
            "customer_id": customer_id,
            "product_id": product_id,
            "quantity": quantity,
            "unit_price": unit_price,
            "total_amount": total_amount,
            "payment_method": random.choice(PAYMENT_METHODS),
            "sale_timestamp": sale_timestamp,
            "channel": random.choice(CHANNELS)
        })

    return pd.DataFrame(sales)


def main():
    print("Generating synthetic customers...")
    customers_df = generate_customers(N_CUSTOMERS)

    print("Generating synthetic products...")
    products_df = generate_products(N_PRODUCTS)

    print("Generating synthetic sales...")
    sales_df = generate_sales(customers_df, products_df, N_SALES)

    customers_path = BASE_PATH / "customers.csv"
    products_path = BASE_PATH / "products.csv"
    sales_path = BASE_PATH / "sales_history.csv"

    customers_df.to_csv(customers_path, index=False)
    products_df.to_csv(products_path, index=False)
    sales_df.to_csv(sales_path, index=False)

    print(f"customers.csv created at: {customers_path}")
    print(f"products.csv created at: {products_path}")
    print(f"sales_history.csv created at: {sales_path}")

    print("\nData summary:")
    print(f"Customers: {customers_df.shape}")
    print(f"Products: {products_df.shape}")
    print(f"Sales: {sales_df.shape}")

    print("\nNull values in sales:")
    print(sales_df.isnull().sum())


if __name__ == "__main__":
    main()