CREATE TABLE IF NOT EXISTS oltp.customers (
    customer_id INT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    city VARCHAR(100),
    country VARCHAR(100),
    created_at TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS oltp.products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    price NUMERIC(10,2) NOT NULL CHECK (price > 0),
    brand VARCHAR(100),
    stock INT CHECK (stock >= 0),
    created_at TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS oltp.sales (
    sale_id INT PRIMARY KEY,
    customer_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10,2) NOT NULL CHECK (unit_price > 0),
    total_amount NUMERIC(12,2) NOT NULL CHECK (total_amount >= 0),
    payment_method VARCHAR(50),
    sale_timestamp TIMESTAMP NOT NULL,
    channel VARCHAR(50),
    CONSTRAINT fk_sales_customer
        FOREIGN KEY (customer_id) REFERENCES oltp.customers(customer_id),
    CONSTRAINT fk_sales_product
        FOREIGN KEY (product_id) REFERENCES oltp.products(product_id)
);