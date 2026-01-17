"""Payment processing API routes."""
from fastapi import APIRouter, BackgroundTasks, HTTPException
from datetime import datetime

from schemas.payment import (
    PaymentRequest,
    SyncResponse,
    AsyncRequest,
    AsyncResponse,
    WebhookPayload,
)
from services.payment_service import PaymentService
from services.webhook_service import WebhookService
from services.config_service import ConfigService
from helpers.payment_logger import log_sync_payment, log_async_payment

router = APIRouter(tags=["payments"])

payment_service = PaymentService()
webhook_service = WebhookService()


@router.post("/sync", response_model=SyncResponse)
async def sync_payment(request: PaymentRequest):
    """
    Synchronous payment processing endpoint.
    
    Processes the payment and returns the result immediately.
    """
    # Prepare payload for logging
    payload = request.model_dump()
    
    # Log processing start
    request_id = log_sync_payment(payload, status="processing")
    
    try:
        status = payment_service.process_payment(
            request.amount, request.currency, request.payment_method
        )
        
        response = SyncResponse(
            amount=request.amount,
            currency=request.currency,
            status=status
        )
        
        # Log success
        log_sync_payment(payload, status="succeeded", request_id=request_id)
        
        return response
    except Exception as e:
        # Log failure
        log_sync_payment(payload, status="failed", request_id=request_id)
        raise


@router.post("/async", response_model=AsyncResponse)
async def async_payment(request: AsyncRequest, background_tasks: BackgroundTasks):
    """
    Asynchronous payment processing endpoint.
    
    Returns immediate ACK and processes payment in background with webhook callback.
    """
    # Prepare payload for logging
    payload = request.model_dump()
    
    # Log processing start
    request_id = log_async_payment(payload, status="processing")
    
    try:
        # Validate callback URL against whitelist
        callback_url_str = str(request.callback_url)
        if not ConfigService.is_url_whitelisted(callback_url_str):
            # Log failure
            log_async_payment(payload, status="failed", request_id=request_id)
            raise HTTPException(
                status_code=403,
                detail=f"Callback URL '{callback_url_str}' is not whitelisted. Please use an allowed callback URL."
            )
        
        # Process the payment
        status = payment_service.process_payment(
            request.amount, request.currency, request.payment_method
        )
        
        # Prepare webhook payload
        webhook_payload = WebhookPayload(
            amount=request.amount,
            currency=request.currency,
            status=status,
            idempotency_key=request.idempotency_key,
            processed_at=datetime.utcnow().isoformat()
        )
        
        # Schedule webhook to be sent after 3 seconds
        background_tasks.add_task(
            webhook_service.send_webhook,
            str(request.callback_url),
            webhook_payload.model_dump()
        )
        
        # Log success
        log_async_payment(payload, status="succeeded", request_id=request_id)
        
        # Return immediate ACK
        return AsyncResponse(
            message="Payment request received and is being processed",
            idempotency_key=request.idempotency_key,
            status="acknowledged"
        )
    except HTTPException:
        # Re-raise HTTP exceptions (already logged)
        raise
    except Exception as e:
        # Log failure for other exceptions
        log_async_payment(payload, status="failed", request_id=request_id)
        raise
