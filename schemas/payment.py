from pydantic import BaseModel, HttpUrl
from typing import Literal
from datetime import datetime


class PaymentRequest(BaseModel):
    """Request model for payment processing."""
    amount: float
    currency: str
    payment_method: str


class SyncResponse(BaseModel):
    """Response model for synchronous payment processing."""
    amount: float
    currency: str
    status: Literal["processed", "not processed"]


class AsyncRequest(BaseModel):
    """Request model for asynchronous payment processing."""
    amount: float
    currency: str
    payment_method: str
    callback_url: HttpUrl
    idempotency_key: str


class AsyncResponse(BaseModel):
    """Response model for asynchronous payment processing acknowledgment."""
    message: str
    idempotency_key: str
    status: str


class WebhookPayload(BaseModel):
    """Payload model for webhook callbacks."""
    amount: float
    currency: str
    status: Literal["processed", "not processed"]
    idempotency_key: str
    processed_at: str
