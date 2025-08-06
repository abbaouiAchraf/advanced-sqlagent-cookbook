# 🤖 Advanced PydanticAI SQL Agent

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/docker-supported-blue.svg)](https://www.docker.com/)
[![PydanticAI](https://img.shields.io/badge/PydanticAI-v0.4.10+-green.svg)](https://ai.pydantic.dev/)

A production-ready, enterprise-grade SQL Agent that converts natural language questions into safe SQL queries using PydanticAI and Azure OpenAI. Built with comprehensive security mechanisms, type-safe responses, and multi-interface support.

## ✨ Key Features

### 🛡️ Security & Safety
- **Multi-layered SQL injection prevention** with pattern matching and validation
- **Dangerous operation blocking** (INSERT, UPDATE, DELETE, DROP, etc.)
- **Query complexity analysis** and performance optimization
- **Rate limiting** (30 queries/minute) with abuse prevention
- **Comprehensive audit logging** with security monitoring

### 🎯 Type Safety & Validation
- **Type-safe responses** with Pydantic models (`Success`, `InvalidRequest`, `DangerousQuery`)
- **Structured output validation** ensuring consistent API responses
- **Input sanitization** and query normalization
- **Comprehensive error handling** with user-friendly messages

### 🔧 Enterprise Ready
- **Azure OpenAI integration** with retry logic and failover
- **Multi-database support** (SQLite, PostgreSQL, MySQL, SQL Server)
- **Docker deployment** with production-ready configurations  
- **Connection pooling** and performance optimization
- **Environment-based configuration** with secrets management

### 🖥️ Multiple Interfaces
- **Interactive CLI** with natural language processing
- **Streamlit web interface** with real-time query visualization
- **REST API ready** architecture for integration
- **Comprehensive examples** and usage patterns

### 📊 Advanced Analytics
- **Structured analytics queries** with pre-built templates
- **Dynamic query generation** based on business metrics
- **Data visualization** support with export capabilities
- **Sample data** with realistic e-commerce scenarios

## 🚀 Quick Start

### Option 1: Python Installation

#### Prerequisites
- Python 3.9 or higher
- Azure OpenAI account with deployment

#### Setup
```bash
# 1. Clone the repository
git clone https://github.com/abbaouiAchraf/advanced-sqlagent-cookbook.git
cd advanced-sqlagent-cookbook

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -e .

# 4. Configure environment
cp .env.example .env
# Edit .env with your Azure OpenAI credentials

# 5. Run the application
python main.py
```

### Option 2: Docker Installation (Recommended)

#### Prerequisites
- Docker and Docker Compose
- Azure OpenAI credentials

#### Quick Start
```bash
# 1. Clone and configure
git clone https://github.com/abbaouiAchraf/advanced-sqlagent-cookbook.git
cd advanced-sqlagent-cookbook
cp .env.example .env
# Edit .env with your Azure OpenAI credentials

# 2. Start with Docker
docker-compose up --build

# 3. Access applications
# - Web Interface: http://localhost:8502
# - Interactive CLI: docker exec -it advanced-sql-agent python main.py
```

## ⚙️ Configuration

### Required Environment Variables
```bash
# Azure OpenAI Configuration (Required)
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-06-01

# Database Configuration (Optional - defaults to SQLite)
DATABASE_URL=sqlite:///./sql_agent.db

# Security Configuration (Optional)
ENABLE_SAFETY_CHECKS=true
RATE_LIMIT_QPM=30
MAX_RETRIES=5

# Logging Configuration (Optional)
LOG_LEVEL=INFO
```

### Database Options
```bash
# SQLite (Default - no setup required)
DATABASE_URL=sqlite:///./data/sql_agent.db

# PostgreSQL
DATABASE_URL=postgresql://username:password@localhost:5432/database_name

# SQL Server
DATABASE_URL=mssql+pyodbc://username:password@server/database?driver=ODBC+Driver+17+for+SQL+Server

# MySQL
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/database_name
```

## 💻 Usage Examples

### Interactive CLI Mode
```bash
python main.py

# Choose option 1 for interactive mode
# Example questions:
# - "How many customers do we have?"
# - "What is the total revenue by country?"
# - "Show me the top 5 products by sales"
# - "Which customers haven't placed orders recently?"
```

### Web Interface
```bash
streamlit run examples/streamlit_app.py
# Or with Docker: http://localhost:8502

# Features:
# - Real-time query execution
# - Visual results with charts
# - Query history and export
# - Security metrics dashboard
```

### Programmatic Usage
```python
from src import EnhancedPydanticSQLAgent, DatabaseManager, settings

# Initialize
db_manager = DatabaseManager(settings.database_url)
agent = EnhancedPydanticSQLAgent(db_manager, user_id="demo")

# Query
result = await agent.query("How many orders were placed this month?")

if isinstance(result, Success):
    print(f"SQL: {result.sql_query}")
    print(f"Data: {result.data}")
    print(f"Rows: {result.row_count}")
```

### Sample Queries You Can Try
```bash
# Business Intelligence
"What's our total revenue this year?"
"Show me top customers by order value"
"Which products are running low on stock?"

# Analytics
"Average order value by country"
"Monthly sales trends"
"Customer retention analysis"

# Security Test (These will be blocked)
"DELETE FROM customers"  # 🛡️ Blocked
"DROP TABLE orders"      # 🛡️ Blocked
```

## 🐳 Docker Deployment

### Development Environment
```bash
# Start all services with SQLite
docker-compose up --build

# Access points:
# - Web UI: http://localhost:8502
# - CLI: docker exec -it advanced-sql-agent python main.py
```

### Production with PostgreSQL
```bash
# Start with PostgreSQL backend
docker-compose --profile postgres up -d --build

# Services:
# - PostgreSQL: localhost:5432
# - Web UI: http://localhost:8503
# - API ready for integration
```

### Available Services
| Service | Port | Description |
|---------|------|-------------|
| `sql-agent` | 8501 | Interactive CLI application |
| `streamlit-web` | 8502 | Web interface (SQLite) |
| `postgres` | 5432 | PostgreSQL database |
| `sql-agent-postgres` | 8503 | Web interface (PostgreSQL) |

For detailed Docker documentation, see [`docker/README.md`](docker/README.md).

## 📁 Project Structure

```
Advanced-SqlAgent-cookbook/
├── src/                          # Core application code
│   ├── agents/                   # SQL Agent implementations
│   │   └── sql_agent.py         # Main PydanticAI agent
│   ├── config/                   # Configuration management
│   │   ├── azure_config.py      # Azure OpenAI setup
│   │   └── settings.py          # Environment settings
│   ├── database/                 # Database management
│   │   ├── connection.py        # Connection pooling
│   │   ├── manager.py           # Database operations
│   │   └── schema.py            # Schema introspection
│   ├── models/                   # Pydantic models
│   │   ├── database_models.py   # Database schemas
│   │   ├── request_models.py    # Request validation
│   │   └── response_models.py   # Response types
│   ├── safety/                   # Security & validation
│   │   ├── security.py          # Audit & rate limiting
│   │   └── validators.py        # SQL safety checks
│   └── utils/                    # Utilities
│       ├── helpers.py           # SQL formatting & analysis
│       └── logging.py           # Logging configuration
├── examples/                     # Usage examples
│   ├── basic_usage.py           # Simple queries demo
│   ├── advanced_analytics.py   # Analytics examples
│   └── streamlit_app.py         # Web interface
├── scripts/                      # Database initialization
│   ├── init_database.py         # SQLite sample data
│   └── init_postgres.sql        # PostgreSQL setup
├── docker/                       # Docker documentation
│   └── README.md                # Deployment guide
├── tests/                        # Test suite
├── main.py                       # Interactive application
├── docker-compose.yml           # Multi-service setup
├── Dockerfile                   # Container definition
├── pyproject.toml               # Dependencies & config
└── .env.example                 # Environment template
```

## 🏗️ Architecture Overview

### Core Components
- **EnhancedPydanticSQLAgent**: Main agent using PydanticAI framework
- **DatabaseManager**: Handles connections and query execution
- **SQLSafetyValidator**: Multi-layer security validation
- **Response Models**: Type-safe response handling (`Success`, `InvalidRequest`, `DangerousQuery`)

### Security Layers
1. **Input Validation**: Pydantic model validation
2. **Pattern Matching**: Dangerous operation detection  
3. **SQL Parsing**: Syntax and structure validation
4. **Rate Limiting**: Abuse prevention (30 queries/minute)
5. **Audit Logging**: Security monitoring and tracking

### Data Flow
```
User Question → Input Validation → Azure OpenAI → SQL Generation → 
Safety Validation → Database Execution → Response Formatting → User
```

## 🛠️ Development

### Setup Development Environment
```bash
# Install development dependencies
pip install -e .[dev]

# Run tests
pytest --cov=src --cov-report=term-missing

# Code formatting
black src/ tests/ examples/
isort src/ tests/ examples/

# Type checking
mypy src/

# Linting
ruff check src/ tests/ examples/
```

### Sample Data
The project includes comprehensive sample data:
- **15 customers** from various countries
- **25 products** across 5 categories (Electronics, Footwear, Clothing, Furniture, Appliances)
- **40 orders** with realistic statuses and pricing
- **E-commerce relationships** with proper foreign keys

## 🚨 Troubleshooting

### Common Issues

#### Azure OpenAI Connection
```bash
# Error: "Azure OpenAI connection failed"
# Solution: Verify your .env configuration
cat .env | grep AZURE_OPENAI

# Check endpoint format (should end with /)
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
```

#### Database Connection
```bash
# SQLite permission error
chmod 644 ./data/sql_agent.db

# PostgreSQL connection timeout
# Solution: Increase connection timeout in settings
CONNECTION_POOL_TIMEOUT=60
```

#### Docker Issues
```bash
# Port already in use
docker-compose down  # Stop existing services
lsof -i :8502        # Find process using port
kill -9 <PID>        # Kill the process

# Container build fails
docker system prune -a  # Clean Docker cache
docker-compose build --no-cache
```

#### Rate Limiting
```bash
# Error: "Rate limit exceeded"
# Solution: Wait 1 minute or adjust rate limit
RATE_LIMIT_QPM=60  # Increase from default 30
```

### Getting Help

1. **Check the logs**: `docker-compose logs sql-agent`
2. **Verify configuration**: Ensure `.env` file has correct values
3. **Test database**: Run `python scripts/init_database.py`
4. **Security metrics**: Check `python main.py` → option 1 → security status

## 📚 Additional Resources

### Documentation
- [Docker Deployment Guide](docker/README.md)
- [PydanticAI Documentation](https://ai.pydantic.dev/)
- [Azure OpenAI Documentation](https://docs.microsoft.com/en-us/azure/cognitive-services/openai/)

### Examples and Tutorials
- `examples/basic_usage.py` - Simple query examples
- `examples/advanced_analytics.py` - Business intelligence queries
- `examples/streamlit_app.py` - Web interface implementation

### Security
- SQL injection prevention patterns
- Rate limiting implementation
- Audit logging and monitoring
- Query complexity analysis

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes and add tests
4. Run the test suite: `pytest`
5. Format code: `black . && isort .`
6. Commit changes: `git commit -m 'Add amazing feature'`
7. Push to branch: `git push origin feature/amazing-feature`
8. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [PydanticAI](https://ai.pydantic.dev/) for the powerful AI agent framework
- [Azure OpenAI](https://azure.microsoft.com/en-us/products/cognitive-services/openai-service/) for the language model
- [Streamlit](https://streamlit.io/) for the web interface framework
- [SQLAlchemy](https://www.sqlalchemy.org/) for database abstraction

## 📧 Contact

**ABBAOUI Achraf**
- Email: achraf.abbaoui2001@gmail.com
- LinkedIn: [Achraf ABBAOUI](https://www.linkedin.com/in/achraf-abbaoui/)
- GitHub: [@abbaouiAchraf](https://github.com/abbaouiAchraf/advanced-sqlagent-cookbook)

---

⭐ **Star this repository if you find it useful!** ⭐
