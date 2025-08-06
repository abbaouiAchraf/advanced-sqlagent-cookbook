from sqlalchemy import MetaData, Table, Column, Integer, String, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.sql import func
from datetime import datetime


metadata = MetaData()

# Example schema for demonstration - replace with your actual schema
customers = Table(
    'customers',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(100), nullable=False),
    Column('email', String(255), nullable=False, unique=True),
    Column('country', String(50)),
    Column('created_at', DateTime, default=func.now()),
    Column('updated_at', DateTime, default=func.now(), onupdate=func.now())
)

products = Table(
    'products',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(200), nullable=False),
    Column('category', String(100)),
    Column('price', Float, nullable=False),
    Column('stock_quantity', Integer, default=0),
    Column('created_at', DateTime, default=func.now())
)

orders = Table(
    'orders',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('customer_id', Integer, ForeignKey('customers.id'), nullable=False),
    Column('order_date', DateTime, default=func.now()),
    Column('status', String(50), default='pending'),
    Column('total_amount', Float, nullable=False),
    Column('created_at', DateTime, default=func.now())
)

order_items = Table(
    'order_items',
    metadata,
    Column('id', Integer, primary_key=True),
    Column('order_id', Integer, ForeignKey('orders.id'), nullable=False),
    Column('product_id', Integer, ForeignKey('products.id'), nullable=False),
    Column('quantity', Integer, nullable=False),
    Column('unit_price', Float, nullable=False),
    Column('total_price', Float, nullable=False)
)