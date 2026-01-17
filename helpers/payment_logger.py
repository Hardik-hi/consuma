"""Helper functions for logging payment requests."""
import time
import uuid
from typing import Dict, Any

from .wal_logger import WALLogger


def generate_request_id() -> str:
    """
    Generate a unique request ID in the format 'pi_xxxxxx'.
    
    Returns:
        A unique request ID string
    """
    # Generate a short unique identifier
    unique_id = str(uuid.uuid4()).replace("-", "")[:12]
    return f"pi_{unique_id}"


def log_sync_payment(
    payload: Dict[str, Any],
    status: str = "processing",
    request_id: str = None
) -> str:
    """
    Log a synchronous payment request to the WAL.
    
    Args:
        payload: The payment request payload
        status: Status of the request ("processing", "succeeded", "failed")
        request_id: Optional request ID (will be generated if not provided)
        
    Returns:
        The request ID used for logging
    """
    if request_id is None:
        request_id = generate_request_id()
    
    logger = WALLogger()
    logger.log_request(
        request_id=request_id,
        request_type="sync_payment",
        payload=payload,
        status=status,
        timestamp=time.time()
    )
    
    return request_id


def log_async_payment(
    payload: Dict[str, Any],
    status: str = "processing",
    request_id: str = None
) -> str:
    """
    Log an asynchronous payment request to the WAL.
    
    Args:
        payload: The payment request payload
        status: Status of the request ("processing", "succeeded", "failed")
        request_id: Optional request ID (will be generated if not provided)
        
    Returns:
        The request ID used for logging
    """
    if request_id is None:
        request_id = generate_request_id()
    
    logger = WALLogger()
    logger.log_request(
        request_id=request_id,
        request_type="async_payment",
        payload=payload,
        status=status,
        timestamp=time.time()
    )
    
    return request_id
