"""API routes for querying request logs."""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List, Dict, Any, Union

from helpers.wal_reader import get_requests_by_type, get_request_by_id

router = APIRouter(tags=["requests"])


@router.get("/requests")
async def get_requests(
    type: Optional[str] = Query(None, description="Filter by request type: 'sync_payment' or 'async_payment'"),
    maxreq: Optional[int] = Query(None, description="Maximum number of requests to return"),
    id: Optional[str] = Query(None, description="Get specific request by request_id")
) -> Union[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Query request logs from the WAL file.
    
    Query parameters:
    - type: Filter by request type ("sync_payment" or "async_payment")
    - maxreq: Maximum number of requests to return
    - id: Get specific request by request_id
    
    Returns:
    - If 'id' is provided: Single request object
    - If 'type' is provided: Array of requests matching the type
    - If neither is provided: Error response
    """
    # If id is provided, return that specific request
    if id:
        request = get_request_by_id(id)
        if request is None:
            raise HTTPException(
                status_code=404,
                detail=f"Request with id '{id}' not found"
            )
        return request
    
    # If type is provided, return filtered requests
    if type:
        if type not in ["sync_payment", "async_payment"]:
            raise HTTPException(
                status_code=400,
                detail="Type must be either 'sync_payment' or 'async_payment'"
            )
        
        requests = get_requests_by_type(type, maxreq)
        return requests
    
    # If neither id nor type is provided, return error
    raise HTTPException(
        status_code=400,
        detail="Either 'id' or 'type' query parameter must be provided"
    )
