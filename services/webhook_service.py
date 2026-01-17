"""Webhook service for sending async callbacks."""
import asyncio
import httpx
from typing import Dict
from datetime import datetime


class WebhookService:
    """Service for handling webhook callbacks."""

    MAX_RETRIES = 3
    INITIAL_DELAY = 3  # Initial delay before first attempt (seconds)
    BASE_BACKOFF = 1  # Base delay for exponential backoff (seconds)
    MAX_BACKOFF = 60  # Maximum backoff delay (seconds)

    @staticmethod
    async def send_webhook(callback_url: str, payload: Dict) -> None:
        """
        Sends webhook to the callback URL after a delay with retry logic and exponential backoff.
        
        Uses exponential backoff for retries:
        - Initial delay: 3 seconds before first attempt
        - Retry delays: BASE_BACKOFF * (2^attempt_number) seconds
        - Example: 1s, 2s, 4s, 8s, etc. (capped at MAX_BACKOFF)
        
        The payload includes 'processed_at' timestamp to maintain sequence of calls.
        
        Args:
            callback_url: URL to send the webhook to
            payload: Data to send in the webhook (must include processed_at for sequencing)
        """
        # Ensure processed_at is in payload for sequencing (should already be set by router)
        if "processed_at" not in payload:
            payload["processed_at"] = datetime.utcnow().isoformat()
        
        # Initial delay before first attempt
        await asyncio.sleep(WebhookService.INITIAL_DELAY)
        
        async with httpx.AsyncClient() as client:
            last_exception = None
            
            for attempt in range(WebhookService.MAX_RETRIES):
                try:
                    # Send payload with processed_at to maintain sequence of calls
                    response = await client.post(
                        callback_url,
                        json=payload,
                        timeout=10.0
                    )
                    
                    # Consider 2xx and 3xx status codes as success
                    if 200 <= response.status_code < 400:
                        print(
                            f"Webhook sent successfully to {callback_url}, "
                            f"status: {response.status_code}, attempt: {attempt + 1}, "
                            f"processed_at: {payload.get('processed_at', 'N/A')}"
                        )
                        return
                    else:
                        # Non-2xx/3xx status codes trigger retry
                        raise Exception(f"Received non-success status code: {response.status_code}")
                        
                except (httpx.RequestError, Exception) as e:
                    last_exception = e
                    attempt_number = attempt + 1
                    
                    if attempt_number < WebhookService.MAX_RETRIES:
                        # Exponential backoff: BASE_BACKOFF * (2^attempt_number)
                        # attempt 0 -> 1s, attempt 1 -> 2s, attempt 2 -> 4s, etc.
                        backoff_delay = min(
                            WebhookService.BASE_BACKOFF * (2 ** attempt),
                            WebhookService.MAX_BACKOFF
                        )
                        print(
                            f"Webhook attempt {attempt_number} failed for {callback_url}: {e}. "
                            f"Retrying in {backoff_delay} seconds... "
                            f"(processed_at: {payload.get('processed_at', 'N/A')})"
                        )
                        await asyncio.sleep(backoff_delay)
                    else:
                        print(
                            f"Webhook failed after {WebhookService.MAX_RETRIES} attempts "
                            f"to {callback_url}: {last_exception}. "
                            f"(processed_at: {payload.get('processed_at', 'N/A')})"
                        )
                        # Log final failure - don't raise to avoid breaking background task
