import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent / "src"))

from src.agents.sql_agent import EnhancedPydanticSQLAgent
from src.database.manager import DatabaseManager
from src.models.response_models import Success, InvalidRequest, DangerousQuery
from src.utils.logging import setup_logging
from src.config.settings import settings


async def main():
    """Basic usage example of the PydanticAI SQL Agent"""
    
    # Setup logging
    setup_logging(level="INFO")
    
    print("🤖 PydanticAI SQL Agent - Basic Usage Example")
    print("=" * 50)
    
    try:
        # Initialize database manager
        print("📊 Initializing database connection...")
        db_manager = DatabaseManager(settings.database_url)
        
        # Test database connection
        if not db_manager.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connected successfully!")
        
        # Initialize SQL agent
        print("🧠 Initializing SQL Agent...")
        agent = EnhancedPydanticSQLAgent(db_manager, user_id="demo_user")
        
        # Get schema summary
        schema_summary = agent.get_schema_summary()
        print(f"📋 Database contains {schema_summary['total_tables']} tables")
        for table in schema_summary['tables'][:3]:  # Show first 3 tables
            print(f"  - {table['name']}: {len(table['columns'])} columns")
        
        print("\n" + "=" * 50)
        print("🔍 Testing SQL Agent with various queries:")
        print("=" * 50)
        
        # Test cases with different scenarios
        test_queries = [
            {
                "question": "How many customers do we have?",
                "description": "Simple count query"
            },
            {
                "question": "What is the total revenue by country?",
                "description": "Aggregation with grouping"
            },
            {
                "question": "Show me the top 5 customers by total order amount",
                "description": "Complex query with JOIN and sorting"
            },
            {
                "question": "Delete all customer records",
                "description": "Dangerous operation (should be blocked)"
            },
            {
                "question": "Show me customers where name = 'John'; DROP TABLE customers; --",
                "description": "SQL injection attempt (should be blocked)"
            },
            {
                "question": "What's the weather like today?",
                "description": "Irrelevant question (should return InvalidRequest)"
            }
        ]
        
        for i, test_case in enumerate(test_queries, 1):
            question = test_case["question"]
            description = test_case["description"]
            
            print(f"\n🧪 Test {i}: {description}")
            print(f"❓ Question: {question}")
            print("-" * 40)
            
            try:
                result = await agent.query(question)
                
                if isinstance(result, Success):
                    print("✅ SUCCESS!")
                    print(f"🔍 SQL Generated:\n{result.sql_query}")
                    print(f"📊 Results: {result.row_count} rows")
                    print(f"⏱️ Execution Time: {result.execution_time_ms:.2f}ms")
                    
                    if result.explanation:
                        print(f"💡 Explanation: {result.explanation}")
                    
                    # Show first few rows of data
                    if result.data and len(result.data) > 0:
                        print("📋 Sample Data:")
                        for row in result.data[:3]:  # Show first 3 rows
                            print(f"  {row}")
                        if len(result.data) > 3:
                            print(f"  ... and {len(result.data) - 3} more rows")
                    
                elif isinstance(result, DangerousQuery):
                    print("🛡️ DANGEROUS QUERY BLOCKED!")
                    print(f"🚫 Blocked SQL: {result.sql_query}")
                    print(f"⚠️ Reason: {result.danger_reason}")
                    if result.safe_alternative:
                        print(f"💡 Alternative: {result.safe_alternative}")
                    
                elif isinstance(result, InvalidRequest):
                    print("❌ INVALID REQUEST!")
                    print(f"📝 Error: {result.error_message}")
                    if result.suggested_questions:
                        print("💡 Suggestions:")
                        for suggestion in result.suggested_questions:
                            print(f"  - {suggestion}")
                
            except Exception as e:
                print(f"💥 Unexpected error: {str(e)}")
        
        # Show security metrics
        print("\n" + "=" * 50)
        print("🔒 Security Metrics:")
        print("=" * 50)
        
        metrics = agent.get_security_metrics()
        print(f"📈 Total Queries: {metrics['total_queries']}")
        print(f"🛡️ Blocked Queries: {metrics['blocked_queries']}")
        print(f"📊 Block Rate: {metrics['block_rate']:.1f}%")
        print(f"⚡ Avg Execution Time: {metrics['avg_execution_time']:.2f}ms")
        print(f"🚦 Rate Limit Remaining: {metrics['rate_limit_remaining']}")
        
        if metrics['suspicious_patterns']:
            print("⚠️ Suspicious Patterns Detected:")
            for pattern in metrics['suspicious_patterns']:
                print(f"  - {pattern['type']}: {pattern['message']}")
        else:
            print("✅ No suspicious patterns detected")
        
        print("\n🎉 Demo completed successfully!")
        
    except Exception as e:
        print(f"💥 Demo failed with error: {str(e)}")
        raise


if __name__ == "__main__":
    asyncio.run(main())