-- ApexPlanet Task 2: core schema and reusable indexes.
DROP TABLE IF EXISTS orders_schema_reference;
CREATE TABLE orders_schema_reference (
    field_name TEXT PRIMARY KEY,
    description TEXT NOT NULL
);
INSERT INTO orders_schema_reference VALUES
    ('order_id', 'Business order identifier'),
    ('customer_id', 'Customer identifier'),
    ('product_id', 'Product identifier'),
    ('sales', 'Order-line sales amount'),
    ('profit', 'Order-line profit amount');

CREATE INDEX IF NOT EXISTS idx_orders_order_date ON orders(order_date);
CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_product ON orders(product_id);
CREATE INDEX IF NOT EXISTS idx_orders_region ON orders(region);
