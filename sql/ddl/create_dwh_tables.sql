CREATE TABLE IF NOT EXISTS staging.raw_customers (
    customer_id INT,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(255),
    city VARCHAR(100),
    country VARCHAR(100),
    created_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS staging.raw_products (
    product_id INT,
    product_name VARCHAR(255),
    category VARCHAR(100),
    price NUMERIC(10,2),
    brand VARCHAR(100),
    stock INT,
    created_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS staging.raw_sales (
    sale_id INT,
    customer_id INT,
    product_id INT,
    quantity INT,
    unit_price NUMERIC(10,2),
    total_amount NUMERIC(12,2),
    payment_method VARCHAR(50),
    sale_timestamp TIMESTAMP,
    channel VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS staging.stream_events_flat (
    event_id VARCHAR(100) PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    event_timestamp TIMESTAMP NOT NULL,
    customer_id INT,
    product_id INT,
    session_id VARCHAR(100),
    channel VARCHAR(50),
    device_type VARCHAR(50),
    payment_method VARCHAR(50),
    amount NUMERIC(12,2)
);

CREATE TABLE IF NOT EXISTS dwh.dim_customers (
    customer_id INT PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    city VARCHAR(100),
    country VARCHAR(100),
    signup_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS dwh.dim_products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    brand VARCHAR(100),
    price NUMERIC(10,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS dwh.fact_sales (
    sale_id INT PRIMARY KEY,
    customer_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price NUMERIC(10,2) NOT NULL,
    total_amount NUMERIC(12,2) NOT NULL,
    payment_method VARCHAR(50),
    sale_timestamp TIMESTAMP NOT NULL,
    sale_date DATE NOT NULL,
    sale_hour INT NOT NULL,
    channel VARCHAR(50),
    CONSTRAINT fk_fact_sales_customer
        FOREIGN KEY (customer_id) REFERENCES dwh.dim_customers(customer_id),
    CONSTRAINT fk_fact_sales_product
        FOREIGN KEY (product_id) REFERENCES dwh.dim_products(product_id)
);

CREATE TABLE IF NOT EXISTS dwh.fact_events (
    event_id VARCHAR(100) PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    event_timestamp TIMESTAMP NOT NULL,
    event_date DATE NOT NULL,
    event_hour INT NOT NULL,
    customer_id INT,
    product_id INT,
    session_id VARCHAR(100),
    channel VARCHAR(50),
    device_type VARCHAR(50),
    payment_method VARCHAR(50),
    amount NUMERIC(12,2)
);

CREATE TABLE IF NOT EXISTS marts.kpi_sales_by_hour (
    sale_date DATE NOT NULL,
    sale_hour INT NOT NULL,
    total_sales NUMERIC(14,2) NOT NULL,
    transactions INT NOT NULL,
    units_sold INT NOT NULL
);

CREATE TABLE IF NOT EXISTS marts.kpi_top_products (
    product_id INT NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    units_sold INT NOT NULL,
    revenue NUMERIC(14,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS marts.kpi_event_funnel (
    event_date DATE NOT NULL,
    product_views INT NOT NULL,
    add_to_cart INT NOT NULL,
    purchases_started INT NOT NULL,
    payments_completed INT NOT NULL,
    conversion_rate NUMERIC(10,4) NOT NULL
);