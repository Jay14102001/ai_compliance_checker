"""
╔══════════════════════════════════════════════════════════════╗
║       AI COMPLIANCE CHECKER - UTILITY HELPERS                ║
╚══════════════════════════════════════════════════════════════╝
"""

import uuid
import time
from datetime import datetime, timezone


def generate_id() -> str:
    """Generate a unique document/analysis ID."""
    return str(uuid.uuid4())[:8].upper()


def get_timestamp() -> str:
    """Get current UTC timestamp in ISO format."""
    return datetime.now(timezone.utc).isoformat()


def measure_time(func):
    """Decorator to measure function execution time in milliseconds."""
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed_ms = int((time.time() - start) * 1000)
        return result, elapsed_ms
    return wrapper


def truncate_text(text: str, max_length: int = 200) -> str:
    """Truncate text with ellipsis if too long."""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."