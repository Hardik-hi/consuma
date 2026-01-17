"""Payment processing API routes."""
from fastapi import APIRouter, BackgroundTasks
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

router = APIRouter(tags=["payments"])

payment_service = PaymentService()
webhook_service = WebhookService()


@router.post("/sync", response_model=SyncResponse)
async def sync_payment(request: PaymentRequest):
    """
    Synchronous payment processing endpoint.
    
    Processes the payment and returns the result immediately.
    """
    status = payment_service.process_payment(
        request.amount, request.currency, request.payment_method
    )
    
    return SyncResponse(
        amount=request.amount,
        currency=request.currency,
        status=status
    )


@router.post("/async", response_model=AsyncResponse)
async def async_payment(request: AsyncRequest, background_tasks: BackgroundTasks):
    """
    Asynchronous payment processing endpoint.
    
    Returns immediate ACK and processes payment in background with webhook callback.
    """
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
    
    # Return immediate ACK
    return AsyncResponse(
        message="Payment request received and is being processed",
        idempotency_key=request.idempotency_key,
        status="acknowledged"
    )
