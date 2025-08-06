import re
from typing import Dict, Any, List
import sqlparse
from sqlparse import format as sql_format


def format_sql_query(query: str) -> str:
    """Format SQL query for better readability"""
    try:
        formatted = sql_format(
            query,
            reindent=True,
            keyword_case='upper',
            identifier_case='lower',
            strip_comments=False,
            use_space_around_operators=True
        )
        return formatted
    except Exception:
        # If formatting fails, return original query
        return query


def extract_table_names(query: str) -> List[str]:
    """Extract table names from SQL query"""
    try:
        parsed = sqlparse.parse(query)[0]
        tables = []
        
        # Simple extraction for FROM and JOIN clauses
        from_pattern = r'\bFROM\s+(\w+)'
        join_pattern = r'\bJOIN\s+(\w+)'
        
        from_matches = re.findall(from_pattern, query, re.IGNORECASE)
        join_matches = re.findall(join_pattern, query, re.IGNORECASE)
        
        tables.extend(from_matches)
        tables.extend(join_matches)
        
        return list(set(tables))  # Remove duplicates
    except Exception:
        return []


def estimate_query_complexity(query: str) -> Dict[str, Any]:
    """Estimate query complexity based on various factors"""
    complexity_score = 0
    factors = {}
    
    query_upper = query.upper()
    
    # Basic complexity factors
    factors['joins'] = query_upper.count('JOIN')
    factors['subqueries'] = query_upper.count('SELECT') - 1  # Minus main SELECT
    factors['where_clauses'] = query_upper.count('WHERE')
    factors['group_by'] = query_upper.count('GROUP BY')
    factors['order_by'] = query_upper.count('ORDER BY')
    factors['having'] = query_upper.count('HAVING')
    factors['unions'] = query_upper.count('UNION')
    
    # Calculate complexity score
    complexity_score += factors['joins'] * 2
    complexity_score += factors['subqueries'] * 3
    complexity_score += factors['where_clauses'] * 1
    complexity_score += factors['group_by'] * 2
    complexity_score += factors['order_by'] * 1
    complexity_score += factors['having'] * 2
    complexity_score += factors['unions'] * 4
    
    # Determine complexity level
    if complexity_score == 0:
        level = "simple"
    elif complexity_score <= 5:
        level = "moderate"
    elif complexity_score <= 15:
        level = "complex"
    else:
        level = "very_complex"
    
    return {
        'score': complexity_score,
        'level': level,
        'factors': factors,
        'estimated_performance': _estimate_performance(complexity_score)
    }


def _estimate_performance(complexity_score: int) -> str:
    """Estimate query performance based on complexity score"""
    if complexity_score == 0:
        return "excellent"
    elif complexity_score <= 3:
        return "good"
    elif complexity_score <= 8:
        return "moderate"
    elif complexity_score <= 15:
        return "poor"
    else:
        return "very_poor"


def sanitize_column_name(column_name: str) -> str:
    """Sanitize column name for safe usage in SQL"""
    # Remove special characters and spaces
    sanitized = re.sub(r'[^\w]', '_', column_name)
    
    # Remove consecutive underscores
    sanitized = re.sub(r'_+', '_', sanitized)
    
    # Remove leading/trailing underscores
    sanitized = sanitized.strip('_')
    
    # Ensure it doesn't start with a number
    if sanitized and sanitized[0].isdigit():
        sanitized = f"col_{sanitized}"
    
    return sanitized.lower()


def build_where_clause(filters: Dict[str, Any]) -> str:
    """Build WHERE clause from filter dictionary"""
    conditions = []
    
    for column, value in filters.items():
        sanitized_column = sanitize_column_name(column)
        
        if isinstance(value, str):
            conditions.append(f"{sanitized_column} = '{value}'")
        elif isinstance(value, (int, float)):
            conditions.append(f"{sanitized_column} = {value}")
        elif isinstance(value, list):
            # IN clause for lists
            if all(isinstance(v, str) for v in value):
                value_list = "', '".join(value)
                conditions.append(f"{sanitized_column} IN ('{value_list}')")
            else:
                value_list = ", ".join(str(v) for v in value)
                conditions.append(f"{sanitized_column} IN ({value_list})")
    
    return " AND ".join(conditions) if conditions else ""


def parse_natural_language_filters(text: str) -> Dict[str, Any]:
    """Extract filters from natural language text"""
    filters = {}
    
    # Simple patterns for common filters
    patterns = {
        r"country\s+(?:is|=|equals?)\s+['\"]?(\w+)['\"]?": "country",
        r"status\s+(?:is|=|equals?)\s+['\"]?(\w+)['\"]?": "status",
        r"year\s+(?:is|=|equals?)\s+(\d{4})": "year",
        r"(?:in|from)\s+(\d{4})": "year",
    }
    
    for pattern, column in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            filters[column] = match.group(1)
    
    return filters