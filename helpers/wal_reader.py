"""Helper functions for reading from the WAL file."""
from typing import List, Dict, Any, Optional

from .wal_logger import WALLogger


def get_requests_by_type(
    request_type: str,
    max_requests: Optional[int] = None
) -> List[Dict[str, Any]]:
    """
    Get requests filtered by type from the WAL.
    
    Args:
        request_type: Type of request ("sync_payment" or "async_payment")
        max_requests: Maximum number of requests to return
        
    Returns:
        List of request entries matching the type
    """
    logger = WALLogger()
    return logger.read_by_type(request_type, max_requests)


def get_request_by_id(request_id: str) -> Optional[Dict[str, Any]]:
    """
    Get a specific request by request_id from the WAL.
    
    Args:
        request_id: The request ID to search for
        
    Returns:
        The request entry if found, None otherwise
    """
    logger = WALLogger()
    return logger.read_by_request_id(request_id)
