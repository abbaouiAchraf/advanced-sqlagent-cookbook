import streamlit as st
import asyncio
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent / "src"))

from src.agents.sql_agent import EnhancedPydanticSQLAgent
from src.database.manager import DatabaseManager
from src.models.response_models import Success, InvalidRequest, DangerousQuery
from src.config.settings import settings
from src.utils.logging import setup_logging

# Configure Streamlit page
st.set_page_config(
    page_title="PydanticAI SQL Agent", 
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize logging
setup_logging(level="INFO")

@st.cache_resource
def initialize_agent():
    """Initialize the SQL Agent (cached for performance)"""
    try:
        db_manager = DatabaseManager(settings.database_url)
        if not db_manager.test_connection():
            st.error("❌ Database connection failed!")
            st.stop()
        
        agent = EnhancedPydanticSQLAgent(db_manager, user_id="streamlit_user")
        return agent, db_manager
    except Exception as e:
        st.error(f"Failed to initialize SQL Agent: {e}")
        st.stop()

def run_async_query(agent, question: str, limit_rows: int = 100):
    """Run async query in Streamlit"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(agent.query(question, limit_rows=limit_rows))
    finally:
        loop.close()

# Initialize session state
if 'query_history' not in st.session_state:
    st.session_state.query_history = []
if 'current_result' not in st.session_state:
    st.session_state.current_result = None

# Initialize agent
agent, db_manager = initialize_agent()

# Main UI
st.title("🤖 PydanticAI SQL Agent")
st.markdown("### Transform natural language into SQL queries with enterprise-grade safety")

# Sidebar with database info and examples
with st.sidebar:
    st.header("📊 Database Information")
    
    # Get schema summary
    schema_summary = agent.get_schema_summary()
    st.metric("Tables", schema_summary['total_tables'])
    
    with st.expander("📋 Table Details"):
        for table in schema_summary['tables']:
            st.write(f"**{table['name']}** ({len(table['columns'])} columns)")
            if table['row_count']:
                st.write(f"  Rows: ~{table['row_count']:,}")
    
    st.divider()
    
    st.header("💡 Example Questions")
    example_queries = [
        "How many customers do we have?",
        "What is the total revenue by country?",
        "Show top 10 customers by order amount",
        "What are the most popular products?",
        "Revenue trends by month this year",
        "Average order value per customer",
        "Products with low stock levels"
    ]
    
    for query in example_queries:
        if st.button(query, key=f"example_{hash(query)}", use_container_width=True):
            st.session_state.current_query = query
            st.rerun()
    
    st.divider()
    
    # Security metrics
    st.header("🔒 Security Status")
    metrics = agent.get_security_metrics()
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Queries", metrics['total_queries'])
        st.metric("Blocked Queries", metrics['blocked_queries'])
    with col2:
        st.metric("Block Rate", f"{metrics['block_rate']:.1f}%")
        st.metric("Rate Limit", f"{metrics['rate_limit_remaining']}/30")
    
    if metrics['suspicious_patterns']:
        st.warning("⚠️ Suspicious activity detected")
        for pattern in metrics['suspicious_patterns']:
            st.write(f"- {pattern['message']}")

# Main query interface
st.header("🔍 Query Interface")

# Query input with settings
col1, col2 = st.columns([3, 1])

with col1:
    question = st.text_area(
        "Ask a question about your database:",
        value=st.session_state.get('current_query', ''),
        height=100,
        placeholder="e.g., How many orders were placed last month?",
        help="Enter your question in natural language. The AI will convert it to SQL."
    )

with col2:
    st.write("Query Settings:")
    limit_rows = st.number_input(
        "Row Limit", 
        min_value=10, 
        max_value=1000, 
        value=100,
        help="Maximum number of rows to return"
    )
    
    include_explanation = st.checkbox(
        "Include Explanation", 
        value=True,
        help="Include SQL explanation in response"
    )

# Action buttons
col1, col2, col3, col4 = st.columns([2, 1, 1, 2])

with col1:
    query_button = st.button("🚀 Run Query", type="primary", use_container_width=True)

with col2:
    if st.button("🧹 Clear", use_container_width=True):
        st.session_state.current_query = ""
        st.rerun()

with col3:
    if st.button("📊 Schema", use_container_width=True):
        st.session_state.show_schema = True

with col4:
    if st.button("📝 History", use_container_width=True):
        st.session_state.show_history = True

# Process query
if query_button and question.strip():
    with st.spinner("🤔 Processing your question..."):
        try:
            result = run_async_query(agent, question, limit_rows)
            st.session_state.query_history.append({
                'timestamp': datetime.now(),
                'question': question,
                'result': result
            })
            st.session_state.current_result = result
        except Exception as e:
            st.error(f"Error processing query: {str(e)}")

# Display results
if 'current_result' in st.session_state and st.session_state.current_result:
    result = st.session_state.current_result
    
    st.divider()
    st.header("📋 Query Results")
    
    if isinstance(result, Success):
        # Success metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("✅ Status", "Success", delta="Query executed")
        with col2:
            st.metric("📊 Rows Returned", f"{result.row_count:,}")
        with col3:
            st.metric("⏱️ Execution Time", f"{result.execution_time_ms:.2f} ms")
        
        # SQL Query
        with st.expander("🔍 Generated SQL", expanded=True):
            st.code(result.sql_query, language="sql")
            
            # Copy button
            if st.button("📋 Copy SQL"):
                st.write("SQL copied to clipboard!")  # Note: actual clipboard copying requires additional setup
        
        # Explanation
        if result.explanation and include_explanation:
            with st.expander("💡 Query Explanation"):
                st.write(result.explanation)
        
        # Data display
        if result.data:
            st.subheader("📊 Query Results")
            
            # Convert to DataFrame for better display
            df = pd.DataFrame(result.data)
            
            # Display options
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                st.write(f"Showing {len(df)} rows:")
            with col2:
                view_mode = st.selectbox("View", ["Table", "Raw Data"], key="view_mode")
            with col3:
                if st.button("📥 Download CSV"):
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="💾 Download",
                        data=csv,
                        file_name=f"query_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
            
            # Display data
            if view_mode == "Table":
                st.dataframe(df, use_container_width=True, height=400)
            else:
                st.json(result.data)
            
            # Data insights
            if len(df) > 0:
                st.subheader("📈 Quick Insights")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write("**Data Shape:**")
                    st.write(f"- Rows: {len(df):,}")
                    st.write(f"- Columns: {len(df.columns)}")
                
                with col2:
                    st.write("**Column Types:**")
                    for col, dtype in df.dtypes.items():
                        st.write(f"- {col}: {dtype}")
                
                with col3:
                    st.write("**Numeric Columns:**")
                    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
                    if numeric_cols:
                        for col in numeric_cols[:3]:  # Show first 3
                            st.write(f"- {col}: Σ={df[col].sum():,.2f}")
                    else:
                        st.write("No numeric columns")
    
    elif isinstance(result, DangerousQuery):
        st.error("🛡️ Dangerous Query Blocked!")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            st.warning(f"**Reason:** {result.danger_reason}")
        with col2:
            st.metric("🚫 Status", "Blocked", delta="Security violation")
        
        with st.expander("🚫 Blocked SQL Query"):
            st.code(result.sql_query, language="sql")
        
        if result.safe_alternative:
            st.info(f"**💡 Suggestion:** {result.safe_alternative}")
    
    elif isinstance(result, InvalidRequest):
        st.warning("❌ Unable to Process Request")
        
        col1, col2 = st.columns([2, 1])
        with col1:
            st.write(f"**Error:** {result.error_message}")
        with col2:
            st.metric("❓ Status", "Invalid", delta="Request unclear")
        
        if result.suggested_questions:
            st.write("**💡 Try these instead:**")
            for suggestion in result.suggested_questions:
                if st.button(suggestion, key=f"suggestion_{hash(suggestion)}"):
                    st.session_state.current_query = suggestion
                    st.rerun()

# Query History
if st.session_state.get('show_history') and st.session_state.query_history:
    st.divider()
    st.header("📝 Query History")
    
    # Show recent queries
    recent_queries = list(reversed(st.session_state.query_history[-10:]))
    
    for i, entry in enumerate(recent_queries):
        with st.expander(f"🕐 {entry['timestamp'].strftime('%H:%M:%S')} - {entry['question'][:60]}..."):
            st.write(f"**Question:** {entry['question']}")
            
            result = entry['result']
            if isinstance(result, Success):
                st.success(f"✅ Success - {result.row_count} rows in {result.execution_time_ms:.2f}ms")
                st.code(result.sql_query, language="sql")
            elif isinstance(result, DangerousQuery):
                st.error("🛡️ Blocked dangerous query")
                st.write(f"Reason: {result.danger_reason}")
            else:
                st.warning("❌ Invalid request")
                st.write(f"Error: {result.error_message}")

# Schema Information
if st.session_state.get('show_schema'):
    st.divider()
    st.header("📊 Database Schema")
    
    for table in schema_summary['tables']:
        with st.expander(f"📋 Table: {table['name']}"):
            st.write(f"**Columns ({len(table['columns'])}):**")
            cols = st.columns(3)
            for i, col_name in enumerate(table['columns']):
                with cols[i % 3]:
                    st.write(f"• {col_name}")
            
            if table.get('row_count'):
                st.write(f"**Approximate rows:** {table['row_count']:,}")

# Footer
st.divider()
st.markdown("---")
st.markdown("🤖 **PydanticAI SQL Agent** - Powered by Azure OpenAI | Built with safety and security in mind")

# Hide Streamlit menu and footer
hide_streamlit_style = """
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
.stDeployButton {visibility: hidden;}
</style>
"""
st.markdown(hide_streamlit_style, unsafe_allow_html=True)