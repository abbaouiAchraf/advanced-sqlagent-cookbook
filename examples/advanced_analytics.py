import asyncio
import sys
from pathlib import Path
from typing import Dict, Any

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent / "src"))

from src.agents.sql_agent import EnhancedPydanticSQLAgent
from src.database.manager import DatabaseManager
from src.models.request_models import AdvancedAnalyticsRequest
from src.models.response_models import Success, InvalidRequest, DangerousQuery
from src.utils.logging import setup_logging
from src.config.settings import settings


class AdvancedAnalyticsAgent:
    """Extended analytics agent with specialized query generation capabilities"""
    
    def __init__(self, sql_agent: EnhancedPydanticSQLAgent):
        self.sql_agent = sql_agent
        
    async def generate_analytics_query(self, request: AdvancedAnalyticsRequest) -> str:
        """Generate analytical SQL queries based on structured request"""
        
        # Build analytical query based on request parameters
        query_parts = []
        
        # SELECT clause based on metric
        if request.metric.lower() == "revenue":
            if request.groupby:
                query_parts.append(f"SELECT {request.groupby}, SUM(total_amount) as total_revenue")
            else:
                query_parts.append("SELECT SUM(total_amount) as total_revenue")
                
        elif request.metric.lower() == "customers":
            if request.groupby:
                query_parts.append(f"SELECT {request.groupby}, COUNT(DISTINCT customer_id) as customer_count")
            else:
                query_parts.append("SELECT COUNT(DISTINCT customer_id) as customer_count")
                
        elif request.metric.lower() == "orders":
            if request.groupby:
                query_parts.append(f"SELECT {request.groupby}, COUNT(*) as order_count")
            else:
                query_parts.append("SELECT COUNT(*) as order_count")
                
        elif request.metric.lower() == "average":
            if request.groupby:
                query_parts.append(f"SELECT {request.groupby}, AVG(total_amount) as avg_order_value")
            else:
                query_parts.append("SELECT AVG(total_amount) as avg_order_value")
        
        # FROM clause - determine main table based on metric
        if request.metric.lower() in ["revenue", "orders", "average"]:
            query_parts.append("FROM orders o")
            if request.groupby and request.groupby in ["country", "name", "email"]:
                query_parts.append("JOIN customers c ON o.customer_id = c.id")
        else:
            query_parts.append("FROM customers c")
            if request.metric.lower() == "customers" and request.groupby not in ["country", "name", "email"]:
                query_parts.append("JOIN orders o ON c.id = o.customer_id")
        
        # WHERE clause for filters
        where_conditions = []
        if request.filter_condition:
            where_conditions.append(request.filter_condition)
        
        if request.time_period:
            if request.time_period.lower() == "last_month":
                where_conditions.append("o.order_date >= DATE('now', '-1 month')")
            elif request.time_period.lower() == "this_year":
                where_conditions.append("o.order_date >= DATE('now', 'start of year')")
            elif "-" in request.time_period:  # Assume YYYY-MM format
                where_conditions.append(f"strftime('%Y-%m', o.order_date) = '{request.time_period}'")
        
        if where_conditions:
            query_parts.append("WHERE " + " AND ".join(where_conditions))
        
        # GROUP BY clause
        if request.groupby:
            if request.groupby in ["country", "name", "email"]:
                query_parts.append(f"GROUP BY c.{request.groupby}")
            else:
                query_parts.append(f"GROUP BY {request.groupby}")
        
        # ORDER BY clause
        if request.groupby:
            order_column = "total_revenue" if request.metric.lower() == "revenue" else f"{request.metric.lower()}_count"
            if request.metric.lower() == "average":
                order_column = "avg_order_value"
            query_parts.append(f"ORDER BY {order_column} {request.order_by}")
        
        # LIMIT clause
        query_parts.append(f"LIMIT {request.limit}")
        
        return " ".join(query_parts)
    
    async def run_analytics_query(self, request: AdvancedAnalyticsRequest) -> Dict[str, Any]:
        """Execute analytics query and return formatted results"""
        
        try:
            # Generate the analytical query
            analytical_query = await self.generate_analytics_query(request)
            
            # Execute using the SQL agent
            result = await self.sql_agent.query(
                f"Execute this analytical query: {analytical_query}",
                limit_rows=request.limit
            )
            
            if isinstance(result, Success):
                return {
                    "success": True,
                    "metric": request.metric,
                    "query": result.sql_query,
                    "data": result.data,
                    "row_count": result.row_count,
                    "execution_time_ms": result.execution_time_ms,
                    "summary": self._generate_summary(request, result.data)
                }
            else:
                return {
                    "success": False,
                    "error": str(result),
                    "metric": request.metric
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"Analytics query failed: {str(e)}",
                "metric": request.metric
            }
    
    def _generate_summary(self, request: AdvancedAnalyticsRequest, data: list) -> str:
        """Generate a summary of the analytics results"""
        
        if not data:
            return "No data found for the specified criteria."
        
        summary_parts = []
        
        if request.metric.lower() == "revenue":
            if request.groupby:
                total = sum(row.get('total_revenue', 0) for row in data)
                top_performer = max(data, key=lambda x: x.get('total_revenue', 0))
                summary_parts.append(f"Total revenue: ${total:,.2f}")
                summary_parts.append(f"Top performer by {request.groupby}: {list(top_performer.values())[0]} (${top_performer.get('total_revenue', 0):,.2f})")
            else:
                revenue = data[0].get('total_revenue', 0)
                summary_parts.append(f"Total revenue: ${revenue:,.2f}")
        
        elif request.metric.lower() == "customers":
            if request.groupby:
                total = sum(row.get('customer_count', 0) for row in data)
                summary_parts.append(f"Total unique customers: {total:,}")
            else:
                customers = data[0].get('customer_count', 0)
                summary_parts.append(f"Total customers: {customers:,}")
        
        elif request.metric.lower() == "orders":
            if request.groupby:
                total = sum(row.get('order_count', 0) for row in data)
                summary_parts.append(f"Total orders: {total:,}")
            else:
                orders = data[0].get('order_count', 0)
                summary_parts.append(f"Total orders: {orders:,}")
        
        elif request.metric.lower() == "average":
            if request.groupby:
                overall_avg = sum(row.get('avg_order_value', 0) for row in data) / len(data)
                summary_parts.append(f"Overall average order value: ${overall_avg:.2f}")
            else:
                avg = data[0].get('avg_order_value', 0)
                summary_parts.append(f"Average order value: ${avg:.2f}")
        
        summary_parts.append(f"Analysis includes {len(data)} data points.")
        
        if request.time_period:
            summary_parts.append(f"Time period: {request.time_period}")
        
        if request.filter_condition:
            summary_parts.append(f"Filtered by: {request.filter_condition}")
        
        return " | ".join(summary_parts)


async def main():
    """Advanced analytics example"""
    
    # Setup logging
    setup_logging(level="INFO")
    
    print("📊 PydanticAI SQL Agent - Advanced Analytics Example")
    print("=" * 60)
    
    try:
        # Initialize database manager and SQL agent
        print("🔧 Initializing components...")
        db_manager = DatabaseManager(settings.database_url)
        sql_agent = EnhancedPydanticSQLAgent(db_manager, user_id="analytics_user")
        analytics_agent = AdvancedAnalyticsAgent(sql_agent)
        
        print("✅ Analytics agent initialized!")
        
        # Define analytical queries to run
        analytics_requests = [
            AdvancedAnalyticsRequest(
                metric="revenue",
                groupby="country",
                time_period="this_year",
                order_by="DESC",
                limit=10
            ),
            AdvancedAnalyticsRequest(
                metric="customers",
                groupby="country",
                filter_condition="status = 'completed'",
                order_by="DESC",
                limit=5
            ),
            AdvancedAnalyticsRequest(
                metric="orders",
                time_period="last_month",
                order_by="DESC",
                limit=1
            ),
            AdvancedAnalyticsRequest(
                metric="average",
                groupby="country",
                filter_condition="status IN ('completed', 'shipped')",
                order_by="DESC",
                limit=10
            )
        ]
        
        print("\n" + "=" * 60)
        print("🚀 Running Advanced Analytics Queries:")
        print("=" * 60)
        
        for i, request in enumerate(analytics_requests, 1):
            print(f"\n📈 Analysis {i}: {request.metric.title()} Analysis")
            if request.groupby:
                print(f"   Grouped by: {request.groupby}")
            if request.time_period:
                print(f"   Time period: {request.time_period}")
            if request.filter_condition:
                print(f"   Filtered by: {request.filter_condition}")
            print(f"   Limit: {request.limit} results")
            print("-" * 50)
            
            # Run the analytics query
            result = await analytics_agent.run_analytics_query(request)
            
            if result["success"]:
                print("✅ SUCCESS!")
                print(f"🔍 Generated SQL:\n{result['query']}")
                print(f"⏱️ Execution Time: {result['execution_time_ms']:.2f}ms")
                print(f"📊 Results: {result['row_count']} rows")
                print(f"💡 Summary: {result['summary']}")
                
                # Display top results
                if result['data']:
                    print("\n📋 Top Results:")
                    for j, row in enumerate(result['data'][:5], 1):
                        print(f"  {j}. {dict(row)}")
                
            else:
                print("❌ FAILED!")
                print(f"💥 Error: {result['error']}")
        
        # Show final metrics
        print("\n" + "=" * 60)
        print("📊 Final Analytics Summary:")
        print("=" * 60)
        
        metrics = sql_agent.get_security_metrics()
        print(f"🔍 Total Queries Executed: {metrics['total_queries']}")
        print(f"⏱️ Average Execution Time: {metrics['avg_execution_time']:.2f}ms")
        print(f"🛡️ Security Status: {metrics['blocked_queries']} blocked queries")
        
        print("\n🎉 Advanced analytics demo completed!")
        
    except Exception as e:
        print(f"💥 Demo failed with error: {str(e)}")
        raise


if __name__ == "__main__":
    asyncio.run(main())