#!/usr/bin/env python3
"""
Database initialization script for the Advanced SQL Agent.
Creates sample tables with realistic e-commerce data for testing.
"""

import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent / "src"))

from src.config.settings import settings
from sqlalchemy import create_engine, text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def create_sample_database():
    """Create sample database with comprehensive e-commerce data"""
    
    engine = create_engine(settings.database_url)
    
    # Comprehensive sample data with realistic e-commerce structure
    sample_data = """
    -- Drop existing tables if they exist
    DROP TABLE IF EXISTS order_items;
    DROP TABLE IF EXISTS orders;
    DROP TABLE IF EXISTS products;
    DROP TABLE IF EXISTS customers;
    
    -- Create customers table
    CREATE TABLE customers (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        country TEXT,
        city TEXT,
        phone TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Create products table
    CREATE TABLE products (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        cost REAL NOT NULL,
        stock_quantity INTEGER DEFAULT 0,
        brand TEXT,
        description TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Create orders table
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER REFERENCES customers(id),
        order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'pending',
        total_amount REAL NOT NULL,
        shipping_cost REAL DEFAULT 0,
        tax_amount REAL DEFAULT 0,
        discount_amount REAL DEFAULT 0,
        shipping_address TEXT,
        payment_method TEXT
    );
    
    -- Create order_items table
    CREATE TABLE order_items (
        id INTEGER PRIMARY KEY,
        order_id INTEGER REFERENCES orders(id),
        product_id INTEGER REFERENCES products(id),
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        total_price REAL NOT NULL,
        discount_applied REAL DEFAULT 0
    );
    
    -- Insert sample customers (15 customers from various countries)
    INSERT INTO customers (id, name, email, country, city, phone) VALUES
    (1, 'John Smith', 'john.smith@email.com', 'USA', 'New York', '+1-555-0101'),
    (2, 'Marie Dupont', 'marie.dupont@email.com', 'France', 'Paris', '+33-1-42-86-88-02'),
    (3, 'Hans Mueller', 'hans.mueller@email.com', 'Germany', 'Berlin', '+49-30-12345678'),
    (4, 'Anna Kowalski', 'anna.kowalski@email.com', 'Poland', 'Warsaw', '+48-22-123-45-67'),
    (5, 'Carlos Silva', 'carlos.silva@email.com', 'Brazil', 'São Paulo', '+55-11-98765-4321'),
    (6, 'Emma Johnson', 'emma.johnson@email.com', 'UK', 'London', '+44-20-7946-0958'),
    (7, 'Hiroshi Tanaka', 'hiroshi.tanaka@email.com', 'Japan', 'Tokyo', '+81-3-1234-5678'),
    (8, 'Sophie Martin', 'sophie.martin@email.com', 'Canada', 'Toronto', '+1-416-555-0123'),
    (9, 'Marco Rossi', 'marco.rossi@email.com', 'Italy', 'Rome', '+39-06-1234-5678'),
    (10, 'Lisa Chen', 'lisa.chen@email.com', 'Singapore', 'Singapore', '+65-6123-4567'),
    (11, 'Ahmed Hassan', 'ahmed.hassan@email.com', 'Egypt', 'Cairo', '+20-2-1234-5678'),
    (12, 'Isabella Garcia', 'isabella.garcia@email.com', 'Spain', 'Madrid', '+34-91-123-4567'),
    (13, 'Raj Patel', 'raj.patel@email.com', 'India', 'Mumbai', '+91-22-1234-5678'),
    (14, 'Olga Petrov', 'olga.petrov@email.com', 'Russia', 'Moscow', '+7-495-123-4567'),
    (15, 'David Kim', 'david.kim@email.com', 'South Korea', 'Seoul', '+82-2-1234-5678');
    
    -- Insert sample products (25 products across different categories)
    INSERT INTO products (id, name, category, price, cost, stock_quantity, brand, description) VALUES
    (1, 'MacBook Pro 14"', 'Electronics', 1999.99, 1500.00, 25, 'Apple', 'High-performance laptop for professionals'),
    (2, 'iPhone 15 Pro', 'Electronics', 1199.99, 800.00, 50, 'Apple', 'Latest smartphone with advanced features'),
    (3, 'Sony WH-1000XM5', 'Electronics', 399.99, 250.00, 100, 'Sony', 'Wireless noise-canceling headphones'),
    (4, 'Samsung 4K Smart TV 55"', 'Electronics', 899.99, 600.00, 20, 'Samsung', '55-inch 4K UHD Smart TV'),
    (5, 'Dell XPS 13', 'Electronics', 1299.99, 900.00, 30, 'Dell', 'Ultrabook with premium design'),
    
    (6, 'Nike Air Max 270', 'Footwear', 149.99, 75.00, 150, 'Nike', 'Comfortable running shoes'),
    (7, 'Adidas Ultraboost 23', 'Footwear', 189.99, 95.00, 120, 'Adidas', 'Performance running shoes'),
    (8, 'Converse Chuck Taylor', 'Footwear', 79.99, 35.00, 200, 'Converse', 'Classic canvas sneakers'),
    (9, 'Dr. Martens 1460', 'Footwear', 179.99, 90.00, 80, 'Dr. Martens', 'Iconic leather boots'),
    (10, 'Vans Old Skool', 'Footwear', 69.99, 30.00, 180, 'Vans', 'Classic skate shoes'),
    
    (11, 'Levis 501 Jeans', 'Clothing', 89.99, 40.00, 300, 'Levis', 'Classic straight-fit jeans'),
    (12, 'Nike Dri-FIT T-Shirt', 'Clothing', 29.99, 12.00, 500, 'Nike', 'Moisture-wicking athletic shirt'),
    (13, 'Patagonia Down Jacket', 'Clothing', 299.99, 150.00, 60, 'Patagonia', 'Insulated outdoor jacket'),
    (14, 'Calvin Klein Hoodie', 'Clothing', 79.99, 35.00, 150, 'Calvin Klein', 'Comfortable cotton hoodie'),
    (15, 'Uniqlo Heattech Base Layer', 'Clothing', 19.99, 8.00, 400, 'Uniqlo', 'Thermal underwear'),
    
    (16, 'Office Ergonomic Chair', 'Furniture', 399.99, 200.00, 40, 'Herman Miller', 'Ergonomic office chair'),
    (17, 'Standing Desk Converter', 'Furniture', 249.99, 125.00, 35, 'FlexiSpot', 'Adjustable standing desk'),
    (18, 'Bookshelf 5-Tier', 'Furniture', 129.99, 65.00, 25, 'IKEA', 'Modern wooden bookshelf'),
    (19, 'Coffee Table Glass Top', 'Furniture', 199.99, 100.00, 20, 'West Elm', 'Contemporary glass coffee table'),
    (20, 'Dining Table Set', 'Furniture', 599.99, 300.00, 15, 'CB2', 'Modern dining table with 4 chairs'),
    
    (21, 'KitchenAid Stand Mixer', 'Appliances', 379.99, 200.00, 30, 'KitchenAid', 'Professional stand mixer'),
    (22, 'Dyson V15 Vacuum', 'Appliances', 749.99, 400.00, 25, 'Dyson', 'Cordless stick vacuum'),
    (23, 'Nespresso Coffee Machine', 'Appliances', 199.99, 100.00, 50, 'Nespresso', 'Automatic coffee maker'),
    (24, 'Instant Pot Duo', 'Appliances', 99.99, 50.00, 80, 'Instant Pot', 'Multi-use pressure cooker'),
    (25, 'Vitamix Blender', 'Appliances', 549.99, 275.00, 20, 'Vitamix', 'High-performance blender');
    
    -- Insert sample orders (50 orders with various statuses)
    INSERT INTO orders (id, customer_id, status, total_amount, shipping_cost, tax_amount, discount_amount, payment_method) VALUES
    (1, 1, 'completed', 2149.98, 0.00, 150.00, 50.00, 'Credit Card'),
    (2, 2, 'completed', 459.98, 15.99, 32.00, 0.00, 'PayPal'),
    (3, 3, 'shipped', 1389.98, 25.99, 97.00, 100.00, 'Credit Card'),
    (4, 4, 'completed', 179.98, 9.99, 12.60, 0.00, 'Debit Card'),
    (5, 5, 'pending', 399.99, 19.99, 28.00, 0.00, 'Credit Card'),
    (6, 6, 'completed', 929.97, 0.00, 65.00, 0.00, 'Apple Pay'),
    (7, 7, 'cancelled', 79.99, 5.99, 5.60, 0.00, 'Credit Card'),
    (8, 8, 'completed', 549.99, 29.99, 38.50, 0.00, 'Credit Card'),
    (9, 9, 'shipped', 249.99, 12.99, 17.50, 0.00, 'PayPal'),
    (10, 10, 'completed', 1999.99, 0.00, 140.00, 200.00, 'Credit Card'),
    (11, 1, 'completed', 89.99, 7.99, 6.30, 0.00, 'Credit Card'),
    (12, 2, 'processing', 379.99, 15.99, 26.60, 20.00, 'Credit Card'),
    (13, 3, 'completed', 149.99, 9.99, 10.50, 0.00, 'Debit Card'),
    (14, 4, 'shipped', 299.99, 19.99, 21.00, 0.00, 'PayPal'),
    (15, 5, 'completed', 199.98, 11.99, 14.00, 0.00, 'Credit Card'),
    (16, 6, 'completed', 69.99, 5.99, 4.90, 0.00, 'Apple Pay'),
    (17, 7, 'processing', 899.99, 39.99, 63.00, 0.00, 'Credit Card'),
    (18, 8, 'completed', 129.99, 8.99, 9.10, 0.00, 'PayPal'),
    (19, 9, 'shipped', 749.99, 0.00, 52.50, 0.00, 'Credit Card'),
    (20, 10, 'completed', 99.99, 7.99, 7.00, 0.00, 'Debit Card'),
    (21, 11, 'completed', 459.98, 19.99, 32.00, 0.00, 'Credit Card'),
    (22, 12, 'processing', 189.99, 11.99, 13.30, 0.00, 'PayPal'),
    (23, 13, 'completed', 599.99, 29.99, 42.00, 0.00, 'Credit Card'),
    (24, 14, 'shipped', 299.98, 15.99, 21.00, 0.00, 'Credit Card'),
    (25, 15, 'completed', 79.99, 6.99, 5.60, 0.00, 'Debit Card'),
    (26, 1, 'processing', 1199.99, 0.00, 84.00, 0.00, 'Apple Pay'),
    (27, 2, 'completed', 179.99, 9.99, 12.60, 0.00, 'Credit Card'),
    (28, 3, 'cancelled', 149.99, 8.99, 10.50, 0.00, 'PayPal'),
    (29, 4, 'completed', 399.99, 19.99, 28.00, 0.00, 'Credit Card'),
    (30, 5, 'shipped', 249.99, 12.99, 17.50, 0.00, 'Debit Card'),
    (31, 6, 'completed', 29.99, 4.99, 2.10, 0.00, 'Credit Card'),
    (32, 7, 'processing', 379.99, 17.99, 26.60, 0.00, 'PayPal'),
    (33, 8, 'completed', 89.99, 7.99, 6.30, 0.00, 'Credit Card'),
    (34, 9, 'shipped', 199.99, 11.99, 14.00, 0.00, 'Apple Pay'),
    (35, 10, 'completed', 69.99, 5.99, 4.90, 0.00, 'Credit Card'),
    (36, 11, 'processing', 749.99, 34.99, 52.50, 50.00, 'Credit Card'),
    (37, 12, 'completed', 129.99, 8.99, 9.10, 0.00, 'PayPal'),
    (38, 13, 'shipped', 299.99, 15.99, 21.00, 0.00, 'Credit Card'),
    (39, 14, 'completed', 99.99, 7.99, 7.00, 0.00, 'Debit Card'),
    (40, 15, 'processing', 549.99, 26.99, 38.50, 0.00, 'Credit Card');
    
    -- Insert order items (comprehensive order details)
    INSERT INTO order_items (order_id, product_id, quantity, unit_price, total_price, discount_applied) VALUES
    -- Order 1: MacBook + iPhone
    (1, 1, 1, 1999.99, 1999.99, 0.00),
    (1, 2, 1, 1199.99, 1199.99, 50.00),
    
    -- Order 2: Headphones + Jacket
    (2, 3, 1, 399.99, 399.99, 0.00),
    (2, 13, 1, 299.99, 299.99, 0.00),
    
    -- Order 3: Dell Laptop + Desk
    (3, 5, 1, 1299.99, 1299.99, 100.00),
    (3, 17, 1, 249.99, 249.99, 0.00),
    
    -- Order 4: Shoes
    (4, 6, 1, 149.99, 149.99, 0.00),
    (4, 10, 1, 69.99, 69.99, 0.00),
    
    -- Order 5: Office Chair
    (5, 16, 1, 399.99, 399.99, 0.00),
    
    -- Order 6: TV + Coffee Table
    (6, 4, 1, 899.99, 899.99, 0.00),
    (6, 19, 1, 199.99, 199.99, 0.00),
    
    -- Order 7: Shoes (cancelled)
    (7, 8, 1, 79.99, 79.99, 0.00),
    
    -- Order 8: Blender
    (8, 25, 1, 549.99, 549.99, 0.00),
    
    -- Order 9: Standing Desk
    (9, 17, 1, 249.99, 249.99, 0.00),
    
    -- Order 10: MacBook (discounted)
    (10, 1, 1, 1999.99, 1999.99, 200.00),
    
    -- Continue with more order items...
    (11, 11, 1, 89.99, 89.99, 0.00),
    (12, 21, 1, 379.99, 379.99, 20.00),
    (13, 6, 1, 149.99, 149.99, 0.00),
    (14, 13, 1, 299.99, 299.99, 0.00),
    (15, 12, 2, 29.99, 59.98, 0.00),
    (15, 15, 1, 19.99, 19.99, 0.00),
    (16, 10, 1, 69.99, 69.99, 0.00),
    (17, 4, 1, 899.99, 899.99, 0.00),
    (18, 18, 1, 129.99, 129.99, 0.00),
    (19, 22, 1, 749.99, 749.99, 0.00),
    (20, 24, 1, 99.99, 99.99, 0.00),
    
    -- Add more varied order items
    (21, 3, 1, 399.99, 399.99, 0.00),
    (21, 14, 1, 79.99, 79.99, 0.00),
    (22, 7, 1, 189.99, 189.99, 0.00),
    (23, 20, 1, 599.99, 599.99, 0.00),
    (24, 11, 2, 89.99, 179.98, 0.00),
    (24, 12, 1, 29.99, 29.99, 0.00),
    (25, 8, 1, 79.99, 79.99, 0.00),
    (26, 2, 1, 1199.99, 1199.99, 0.00),
    (27, 9, 1, 179.99, 179.99, 0.00),
    (28, 6, 1, 149.99, 149.99, 0.00),
    (29, 16, 1, 399.99, 399.99, 0.00),
    (30, 17, 1, 249.99, 249.99, 0.00),
    (31, 12, 1, 29.99, 29.99, 0.00),
    (32, 21, 1, 379.99, 379.99, 0.00),
    (33, 11, 1, 89.99, 89.99, 0.00),
    (34, 19, 1, 199.99, 199.99, 0.00),
    (35, 10, 1, 69.99, 69.99, 0.00),
    (36, 22, 1, 749.99, 749.99, 50.00),
    (37, 18, 1, 129.99, 129.99, 0.00),
    (38, 13, 1, 299.99, 299.99, 0.00),
    (39, 24, 1, 99.99, 99.99, 0.00),
    (40, 25, 1, 549.99, 549.99, 0.00);
    """
    
    try:
        with engine.connect() as conn:
            # Execute each statement
            for statement in sample_data.split(';'):
                statement = statement.strip()
                if statement and not statement.startswith('--'):
                    conn.execute(text(statement))
            conn.commit()
        
        logger.info("✅ Sample database created successfully!")
        logger.info("📊 Database contains:")
        logger.info("   - 15 customers from various countries")
        logger.info("   - 25 products across 5 categories")  
        logger.info("   - 40 orders with different statuses")
        logger.info("   - 45+ order items with realistic pricing")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to create sample database: {e}")
        return False


async def main():
    """Main function to initialize the database"""
    print("🏗️ Database Initialization Script")
    print("=" * 50)
    print("This will create sample tables with e-commerce data.")
    print("⚠️  WARNING: This will DROP existing tables if they exist!")
    
    confirm = input("\nProceed? (y/N): ").strip().lower()
    if confirm not in ['y', 'yes']:
        print("❌ Database initialization cancelled.")
        return
    
    print("🔧 Initializing database...")
    success = await create_sample_database()
    
    if success:
        print("\n🎉 Database initialization completed successfully!")
        print("You can now run the SQL Agent examples or use the interactive mode.")
        print("\nNext steps:")
        print("  python main.py                    # Interactive menu")
        print("  python examples/basic_usage.py    # Basic examples")
        print("  streamlit run examples/streamlit_app.py  # Web interface")
    else:
        print("\n💥 Database initialization failed. Please check the logs.")


if __name__ == "__main__":
    asyncio.run(main())