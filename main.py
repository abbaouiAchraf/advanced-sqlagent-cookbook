import asyncio
import sys
from pathlib import Path
from typing import Optional

# Add src to path for imports
sys.path.append(str(Path(__file__).parent / "src"))

from src.agents.sql_agent import EnhancedPydanticSQLAgent
from src.database.manager import DatabaseManager
from src.models.response_models import Success, InvalidRequest, DangerousQuery
from src.utils.logging import setup_logging
from src.config.settings import settings


async def create_sample_database():
    """Create sample database with demo data"""
    from sqlalchemy import create_engine, text
    
    engine = create_engine(settings.database_url)
    
    # Create sample tables and insert demo data
    sample_data = """
    -- Create customers table
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        country TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Create products table
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT,
        price REAL NOT NULL,
        stock_quantity INTEGER DEFAULT 0
    );
    
    -- Create orders table
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER REFERENCES customers(id),
        order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'pending',
        total_amount REAL NOT NULL
    );
    
    -- Create order_items table
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY,
        order_id INTEGER REFERENCES orders(id),
        product_id INTEGER REFERENCES products(id),
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        total_price REAL NOT NULL
    );
    
    -- Insert sample customers
    INSERT OR IGNORE INTO customers (id, name, email, country) VALUES
    (1, 'John Smith', 'john@example.com', 'USA'),
    (2, 'Marie Dupont', 'marie@example.com', 'France'),
    (3, 'Hans Mueller', 'hans@example.com', 'Germany'),
    (4, 'Anna Kowalski', 'anna@example.com', 'Poland'),
    (5, 'Carlos Silva', 'carlos@example.com', 'Brazil');
    
    -- Insert sample products
    INSERT OR IGNORE INTO products (id, name, category, price, stock_quantity) VALUES
    (1, 'Laptop Pro', 'Electronics', 1299.99, 50),
    (2, 'Wireless Headphones', 'Electronics', 199.99, 100),
    (3, 'Coffee Maker', 'Appliances', 89.99, 25),
    (4, 'Running Shoes', 'Sports', 129.99, 75),
    (5, 'Desk Chair', 'Furniture', 249.99, 30);
    
    -- Insert sample orders
    INSERT OR IGNORE INTO orders (id, customer_id, status, total_amount) VALUES
    (1, 1, 'completed', 1299.99),
    (2, 2, 'completed', 289.98),
    (3, 1, 'shipped', 89.99),
    (4, 3, 'completed', 379.98),
    (5, 4, 'pending', 249.99);
    
    -- Insert sample order items
    INSERT OR IGNORE INTO order_items (order_id, product_id, quantity, unit_price, total_price) VALUES
    (1, 1, 1, 1299.99, 1299.99),
    (2, 2, 1, 199.99, 199.99),
    (2, 3, 1, 89.99, 89.99),
    (3, 3, 1, 89.99, 89.99),
    (4, 2, 1, 199.99, 199.99),
    (4, 4, 1, 129.99, 129.99),
    (4, 1, 1, 1299.99, 1299.99),
    (5, 5, 1, 249.99, 249.99);
    """
    
    try:
        with engine.connect() as conn:
            # Execute each statement
            for statement in sample_data.split(';'):
                if statement.strip():
                    conn.execute(text(statement.strip()))
            conn.commit()
        
        print("✅ Sample database created successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Failed to create sample database: {e}")
        return False


async def interactive_mode():
    """Interactive mode for querying the database"""
    print("\n🔍 Interactive Query Mode")
    print("Type your questions in natural language, or 'quit' to exit")
    print("-" * 60)
    
    # Initialize database manager and agent
    db_manager = DatabaseManager(settings.database_url)
    if not db_manager.test_connection():
        print("❌ Database connection failed!")
        return
    
    agent = EnhancedPydanticSQLAgent(db_manager, user_id="interactive_user")
    
    while True:
        try:
            question = input("\n❓ Your question: ").strip()
            
            if question.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            
            if not question:
                continue
            
            print("🤔 Processing your question...")
            result = await agent.query(question)
            
            if isinstance(result, Success):
                print(f"\n✅ SUCCESS!")
                print(f"🔍 Generated SQL:\n{result.sql_query}")
                print(f"📊 Results: {result.row_count} rows in {result.execution_time_ms:.2f}ms")
                
                if result.explanation:
                    print(f"💡 Explanation: {result.explanation}")
                
                # Display data in a readable format
                if result.data:
                    print("\n📋 Query Results:")
                    for i, row in enumerate(result.data[:10], 1):  # Show first 10 rows
                        print(f"  {i}. {dict(row)}")
                    
                    if len(result.data) > 10:
                        print(f"  ... and {len(result.data) - 10} more rows")
                
            elif isinstance(result, DangerousQuery):
                print(f"\n🛡️ DANGEROUS QUERY BLOCKED!")
                print(f"⚠️ Reason: {result.danger_reason}")
                if result.safe_alternative:
                    print(f"💡 Try instead: {result.safe_alternative}")
                
            elif isinstance(result, InvalidRequest):
                print(f"\n❌ INVALID REQUEST")
                print(f"📝 Error: {result.error_message}")
                if result.suggested_questions:
                    print("💡 Try these questions:")
                    for suggestion in result.suggested_questions:
                        print(f"  - {suggestion}")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"💥 Error: {str(e)}")


async def main():
    """Main entry point for the Advanced SQL Agent"""
    print("🤖 Advanced PydanticAI SQL Agent")
    print("=" * 50)
    
    # Setup logging
    setup_logging(level="INFO")
    
    # Check if we need to create sample database
    db_manager = DatabaseManager(settings.database_url)
    if not db_manager.test_connection():
        print("📊 Creating sample database...")
        await create_sample_database()
    else:
        print("✅ Database connected successfully!")
    
    # Show menu options
    print("\nChoose an option:")
    print("1. 🔍 Interactive Query Mode")
    print("2. 📊 Run Basic Usage Example")
    print("3. 📈 Run Advanced Analytics Example")
    print("4. 🌐 Launch Streamlit Web Interface")
    print("5. 🏗️ Initialize Sample Database")
    
    try:
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            await interactive_mode()
        elif choice == "2":
            print("📊 Running basic usage example...")
            import subprocess
            subprocess.run([sys.executable, "examples/basic_usage.py"])
        elif choice == "3":
            print("📈 Running advanced analytics example...")
            import subprocess
            subprocess.run([sys.executable, "examples/advanced_analytics.py"])
        elif choice == "4":
            print("🌐 Launching Streamlit web interface...")
            import subprocess
            subprocess.run(["streamlit", "run", "examples/streamlit_app.py"])
        elif choice == "5":
            print("🏗️ Initializing sample database...")
            await create_sample_database()
        else:
            print("❌ Invalid choice. Please run again.")
            
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"💥 Error: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())
