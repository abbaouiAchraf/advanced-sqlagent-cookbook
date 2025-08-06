-- PostgreSQL initialization script for Docker
-- This script creates the sample data for PostgreSQL container

-- Create customers table
CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    country VARCHAR(50),
    city VARCHAR(100),
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create products table
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    category VARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    cost DECIMAL(10,2) NOT NULL,
    stock_quantity INTEGER DEFAULT 0,
    brand VARCHAR(100),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create orders table
CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'pending',
    total_amount DECIMAL(10,2) NOT NULL,
    shipping_cost DECIMAL(10,2) DEFAULT 0,
    tax_amount DECIMAL(10,2) DEFAULT 0,
    discount_amount DECIMAL(10,2) DEFAULT 0,
    shipping_address TEXT,
    payment_method VARCHAR(50)
);

-- Create order_items table
CREATE TABLE IF NOT EXISTS order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    discount_applied DECIMAL(10,2) DEFAULT 0
);

-- Insert sample customers
INSERT INTO customers (name, email, country, city, phone) VALUES
('John Smith', 'john.smith@email.com', 'USA', 'New York', '+1-555-0101'),
('Marie Dupont', 'marie.dupont@email.com', 'France', 'Paris', '+33-1-42-86-88-02'),
('Hans Mueller', 'hans.mueller@email.com', 'Germany', 'Berlin', '+49-30-12345678'),
('Anna Kowalski', 'anna.kowalski@email.com', 'Poland', 'Warsaw', '+48-22-123-45-67'),
('Carlos Silva', 'carlos.silva@email.com', 'Brazil', 'São Paulo', '+55-11-98765-4321');

-- Insert sample products
INSERT INTO products (name, category, price, cost, stock_quantity, brand, description) VALUES
('MacBook Pro 14"', 'Electronics', 1999.99, 1500.00, 25, 'Apple', 'High-performance laptop'),
('iPhone 15 Pro', 'Electronics', 1199.99, 800.00, 50, 'Apple', 'Latest smartphone'),
('Sony WH-1000XM5', 'Electronics', 399.99, 250.00, 100, 'Sony', 'Noise-canceling headphones'),
('Nike Air Max 270', 'Footwear', 149.99, 75.00, 150, 'Nike', 'Comfortable running shoes'),
('Levis 501 Jeans', 'Clothing', 89.99, 40.00, 300, 'Levis', 'Classic jeans');

-- Insert sample orders
INSERT INTO orders (customer_id, status, total_amount, shipping_cost, tax_amount, payment_method) VALUES
(1, 'completed', 1999.99, 0.00, 140.00, 'Credit Card'),
(2, 'shipped', 399.99, 15.99, 28.00, 'PayPal'),
(3, 'pending', 149.99, 9.99, 10.50, 'Credit Card'),
(4, 'completed', 89.99, 7.99, 6.30, 'Debit Card'),
(5, 'processing', 1199.99, 0.00, 84.00, 'Apple Pay');

-- Insert sample order items
INSERT INTO order_items (order_id, product_id, quantity, unit_price, total_price) VALUES
(1, 1, 1, 1999.99, 1999.99),
(2, 3, 1, 399.99, 399.99),
(3, 4, 1, 149.99, 149.99),
(4, 5, 1, 89.99, 89.99),
(5, 2, 1, 1199.99, 1199.99);