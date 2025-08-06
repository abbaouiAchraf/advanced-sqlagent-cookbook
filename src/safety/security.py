from typing import List, Dict, Any, Optional
import hashlib
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class QueryAuditLog:
    """Audit logging for SQL queries with security monitoring"""
    
    def __init__(self):
        self.query_history: List[Dict[str, Any]] = []
        self.blocked_queries: List[Dict[str, Any]] = []
        self.max_history = 1000

    def log_query(self, query: str, user_id: Optional[str] = None, 
                  execution_time: Optional[float] = None, 
                  row_count: Optional[int] = None,
                  status: str = "success") -> None:
        """Log a query execution"""
        
        query_hash = hashlib.sha256(query.encode()).hexdigest()[:16]
        
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'query_hash': query_hash,
            'query': query,
            'user_id': user_id,
            'execution_time_ms': execution_time,
            'row_count': row_count,
            'status': status,
            'query_length': len(query)
        }
        
        if status == "blocked":
            self.blocked_queries.append(log_entry)
            logger.warning(f"Blocked dangerous query: {query_hash}")
        else:
            self.query_history.append(log_entry)
        
        # Maintain history size
        if len(self.query_history) > self.max_history:
            self.query_history = self.query_history[-self.max_history:]
        
        if len(self.blocked_queries) > self.max_history // 10:
            self.blocked_queries = self.blocked_queries[-self.max_history // 10:]

    def get_security_metrics(self) -> Dict[str, Any]:
        """Get security metrics from query logs"""
        total_queries = len(self.query_history)
        blocked_queries = len(self.blocked_queries)
        
        if total_queries == 0:
            return {
                'total_queries': 0,
                'blocked_queries': 0,
                'block_rate': 0.0,
                'recent_activity': []
            }
        
        # Calculate recent activity (last hour)
        recent_time = datetime.now() - timedelta(hours=1)
        recent_queries = [
            q for q in self.query_history 
            if datetime.fromisoformat(q['timestamp']) > recent_time
        ]
        
        return {
            'total_queries': total_queries,
            'blocked_queries': blocked_queries,
            'block_rate': blocked_queries / (total_queries + blocked_queries) * 100,
            'recent_queries_1h': len(recent_queries),
            'avg_execution_time': sum(
                q.get('execution_time_ms', 0) for q in self.query_history
            ) / total_queries if total_queries > 0 else 0,
            'recent_activity': recent_queries[-10:]  # Last 10 recent queries
        }

    def detect_suspicious_patterns(self) -> List[Dict[str, Any]]:
        """Detect suspicious query patterns"""
        suspicious = []
        
        # Check for repeated failed attempts
        recent_blocked = [
            q for q in self.blocked_queries
            if datetime.fromisoformat(q['timestamp']) > datetime.now() - timedelta(minutes=10)
        ]
        
        if len(recent_blocked) > 5:
            suspicious.append({
                'type': 'repeated_blocked_queries',
                'count': len(recent_blocked),
                'message': f"Too many blocked queries in the last 10 minutes: {len(recent_blocked)}"
            })
        
        # Check for unusual query patterns
        query_lengths = [q['query_length'] for q in self.query_history[-50:]]  # Last 50 queries
        if query_lengths:
            avg_length = sum(query_lengths) / len(query_lengths)
            long_queries = [q for q in self.query_history[-10:] if q['query_length'] > avg_length * 2]
            
            if long_queries:
                suspicious.append({
                    'type': 'unusually_long_queries',
                    'count': len(long_queries),
                    'message': f"Detected {len(long_queries)} unusually long queries"
                })
        
        return suspicious


class RateLimiter:
    """Rate limiting for query execution to prevent abuse"""
    
    def __init__(self, max_queries_per_minute: int = 60):
        self.max_queries = max_queries_per_minute
        self.query_times: List[datetime] = []

    def is_allowed(self) -> bool:
        """Check if a new query is allowed based on rate limits"""
        now = datetime.now()
        
        # Remove queries older than 1 minute
        cutoff_time = now - timedelta(minutes=1)
        self.query_times = [t for t in self.query_times if t > cutoff_time]
        
        # Check if under limit
        if len(self.query_times) < self.max_queries:
            self.query_times.append(now)
            return True
        
        return False

    def get_remaining_quota(self) -> int:
        """Get remaining query quota for current minute"""
        now = datetime.now()
        cutoff_time = now - timedelta(minutes=1)
        recent_queries = [t for t in self.query_times if t > cutoff_time]
        return max(0, self.max_queries - len(recent_queries))