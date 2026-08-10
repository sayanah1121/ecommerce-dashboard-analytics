-- dim_customers
CREATE TABLE dim_customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_unique_id VARCHAR(36) NOT NULL,
    customer_name VARCHAR(100),
    email VARCHAR(150),
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(20),
    signup_date DATE,
    customer_segment VARCHAR(20)  -- populated later via RFM
) ENGINE=InnoDB;

-- dim_products
CREATE TABLE dim_products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    product_sku VARCHAR(50) NOT NULL,
    product_name VARCHAR(200),
    category VARCHAR(100),
    sub_category VARCHAR(100),
    unit_price DECIMAL(10,2),
    weight_grams INT
) ENGINE=InnoDB;

-- dim_sellers
CREATE TABLE dim_sellers (
    seller_id INT PRIMARY KEY AUTO_INCREMENT,
    seller_name VARCHAR(150),
    city VARCHAR(100),
    state VARCHAR(50),
    seller_since DATE,
    seller_tier VARCHAR(20)  -- e.g., Gold/Silver/Bronze based on volume
) ENGINE=InnoDB;

-- dim_geography
CREATE TABLE dim_geography (
    geography_id INT PRIMARY KEY AUTO_INCREMENT,
    city VARCHAR(100),
    state VARCHAR(50),
    region VARCHAR(50),      -- e.g., North/South/East/West
    zip_code VARCHAR(20),
    avg_delivery_days_baseline DECIMAL(4,1)  -- used to inject realistic delay patterns
) ENGINE=InnoDB;

-- dim_date
CREATE TABLE dim_date (
    date_id INT PRIMARY KEY,        -- format YYYYMMDD
    full_date DATE NOT NULL,
    day INT,
    month INT,
    month_name VARCHAR(20),
    quarter INT,
    year INT,
    day_of_week VARCHAR(20),
    is_weekend BOOLEAN,
    is_festive_season BOOLEAN       -- flags seasonal spikes (Diwali/BFCM equivalents)
) ENGINE=InnoDB;

-- fact_orders
CREATE TABLE fact_orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    order_date_id INT NOT NULL,
    delivery_date_id INT,
    order_status VARCHAR(30),        -- delivered/cancelled/returned/shipped
    order_total DECIMAL(12,2),
    delivery_delay_days INT,          -- actual - expected
    FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id),
    FOREIGN KEY (order_date_id) REFERENCES dim_date(date_id),
    FOREIGN KEY (delivery_date_id) REFERENCES dim_date(date_id)
) ENGINE=InnoDB;

-- fact_order_items
CREATE TABLE fact_order_items (
    order_item_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    seller_id INT NOT NULL,
    quantity INT,
    unit_price DECIMAL(10,2),
    item_total DECIMAL(12,2),
    FOREIGN KEY (order_id) REFERENCES fact_orders(order_id),
    FOREIGN KEY (product_id) REFERENCES dim_products(product_id),
    FOREIGN KEY (seller_id) REFERENCES dim_sellers(seller_id)
) ENGINE=InnoDB;

-- fact_payments
CREATE TABLE fact_payments (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    payment_type VARCHAR(30),        -- credit_card/UPI/wallet/COD
    installments INT DEFAULT 1,
    payment_value DECIMAL(12,2),
    FOREIGN KEY (order_id) REFERENCES fact_orders(order_id)
) ENGINE=InnoDB;

-- fact_reviews
CREATE TABLE fact_reviews (
    review_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    review_score INT,                -- 1-5
    review_date_id INT,
    review_text VARCHAR(500),
    FOREIGN KEY (order_id) REFERENCES fact_orders(order_id),
    FOREIGN KEY (product_id) REFERENCES dim_products(product_id),
    FOREIGN KEY (review_date_id) REFERENCES dim_date(date_id)
) ENGINE=InnoDB;