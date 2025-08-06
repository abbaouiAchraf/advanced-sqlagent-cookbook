import re
from typing import List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class SQLSafetyValidator:
    """Comprehensive SQL safety validation for preventing dangerous operations and SQL injection"""
    
    DANGEROUS_KEYWORDS = [
        'INSERT', 'UPDATE', 'DELETE', 'DROP', 'CREATE', 'ALTER', 
        'TRUNCATE', 'EXEC', 'EXECUTE', 'MERGE', 'REPLACE',
        'GRANT', 'REVOKE', 'COMMIT', 'ROLLBACK', 'SAVEPOINT'
    ]
    
    INJECTION_PATTERNS = [
        r'--[^\r\n]*',  # Single line SQL comments
        r'/\*.*?\*/',  # Multi-line SQL comments
        r';\s*\w+',  # Multiple statements
        r'(union|UNION)\s+(all\s+)?(select|SELECT)',  # Union-based injection
        r'(or|OR)\s+\d+\s*=\s*\d+',  # Boolean-based injection
        r'(and|AND)\s+\d+\s*=\s*\d+',  # Boolean-based injection
        r'(or|OR)\s+(true|TRUE|false|FALSE)',  # Boolean injection with literals
        r'(into|INTO)\s+(outfile|OUTFILE|dumpfile|DUMPFILE)',  # File operations
        r'(load_file|LOAD_FILE)\s*\(',  # File reading functions
        r'(benchmark|BENCHMARK|sleep|SLEEP)\s*\(',  # Time-based injection
        r'(concat|CONCAT|group_concat|GROUP_CONCAT)\s*\(',  # String concatenation attacks
        r'(information_schema|INFORMATION_SCHEMA)',  # Schema information access
        r'(sys\.|SYS\.)',  # System schema access
        r'(mysql\.|MYSQL\.)',  # MySQL system access
        r'(pg_|PG_)',  # PostgreSQL system functions
        r'(xp_|XP_)',  # SQL Server extended procedures
    ]
    
    ALLOWED_FUNCTIONS = [
        'COUNT', 'SUM', 'AVG', 'MIN', 'MAX', 'UPPER', 'LOWER', 
        'LENGTH', 'SUBSTRING', 'ROUND', 'FLOOR', 'CEIL',
        'YEAR', 'MONTH', 'DAY', 'DATE', 'NOW', 'CURRENT_DATE',
        'COALESCE', 'NULLIF', 'CASE', 'WHEN', 'THEN', 'ELSE', 'END'
    ]

    @classmethod
    def validate_query(cls, sql_query: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Comprehensive SQL query validation
        Returns: (is_safe, danger_reason, safe_alternative)
        """
        if not sql_query or not sql_query.strip():
            return False, "Empty query provided", "Please provide a valid SELECT query"
        
        sql_upper = sql_query.upper().strip()
        
        # Remove extra whitespace and normalize
        normalized_query = ' '.join(sql_query.split())
        
        # Check if query starts with SELECT
        if not sql_upper.startswith('SELECT'):
            return False, "Only SELECT queries are allowed", "Start your query with SELECT"
        
        # Check for dangerous keywords
        for keyword in cls.DANGEROUS_KEYWORDS:
            pattern = rf'\b{keyword}\b'
            if re.search(pattern, sql_upper):
                return False, f"Contains dangerous operation: {keyword}", "Use only SELECT queries for data retrieval"
        
        # Check for SQL injection patterns
        for pattern in cls.INJECTION_PATTERNS:
            if re.search(pattern, sql_query, re.IGNORECASE | re.DOTALL):
                return False, "Contains potentially dangerous patterns", "Use clean SELECT statements without suspicious patterns"
        
        # Check for excessive wildcards (potential for large data dumps)
        if sql_query.count('*') > 3:
            return False, "Too many wildcard selectors", "Use specific column names instead of multiple wildcards"
        
        # Validate parentheses balance (prevents malformed subqueries)
        if not cls._validate_parentheses(sql_query):
            return False, "Unbalanced parentheses in query", "Ensure all parentheses are properly balanced"
        
        # Check for reasonable query length
        if len(sql_query) > 2000:
            return False, "Query is too long", "Keep queries under 2000 characters"
        
        # Validate string literals (check for quote injection)
        if not cls._validate_string_literals(sql_query):
            return False, "Invalid string literals detected", "Ensure all string literals are properly quoted"
        
        logger.info(f"Query passed safety validation: {sql_query[:100]}...")
        return True, None, None

    @classmethod
    def sanitize_query(cls, sql_query: str) -> str:
        """Sanitize SQL query by removing dangerous elements"""
        # Remove SQL comments
        sql_query = re.sub(r'--[^\r\n]*', '', sql_query)
        sql_query = re.sub(r'/\*.*?\*/', '', sql_query, flags=re.DOTALL)
        
        # Remove multiple semicolons
        sql_query = re.sub(r';+', ';', sql_query)
        sql_query = sql_query.rstrip(';')
        
        # Normalize whitespace
        sql_query = ' '.join(sql_query.split())
        
        return sql_query.strip()

    @classmethod
    def _validate_parentheses(cls, query: str) -> bool:
        """Validate that parentheses are properly balanced"""
        count = 0
        for char in query:
            if char == '(':
                count += 1
            elif char == ')':
                count -= 1
                if count < 0:
                    return False
        return count == 0

    @classmethod
    def _validate_string_literals(cls, query: str) -> bool:
        """Validate that string literals are properly formed"""
        # Check for unescaped quotes
        single_quotes = query.count("'")
        double_quotes = query.count('"')
        
        # Basic validation: even number of quotes (pairs)
        return single_quotes % 2 == 0 and double_quotes % 2 == 0

    @classmethod
    def get_safety_report(cls, sql_query: str) -> dict:
        """Generate a comprehensive safety report for a query"""
        is_safe, reason, alternative = cls.validate_query(sql_query)
        
        report = {
            'is_safe': is_safe,
            'query': sql_query,
            'danger_reason': reason,
            'safe_alternative': alternative,
            'query_length': len(sql_query),
            'contains_comments': bool(re.search(r'(--|/\*)', sql_query)),
            'starts_with_select': sql_query.upper().strip().startswith('SELECT'),
            'parentheses_balanced': cls._validate_parentheses(sql_query),
            'string_literals_valid': cls._validate_string_literals(sql_query),
        }
        
        # Check for specific patterns
        for keyword in cls.DANGEROUS_KEYWORDS:
            if keyword in sql_query.upper():
                report[f'contains_{keyword.lower()}'] = True
        
        return report