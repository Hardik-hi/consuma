"""Webhook service for sending async callbacks."""
import asyncio
import httpx
from typing import Dict


class WebhookService:
    """Service for handling webhook callbacks."""

    @staticmethod
    async def send_webhook(callback_url: str, payload: Dict) -> None:
        """
        Sends webhook to the callback URL after a delay.
        
        Args:
            callback_url: URL to send the webhook to
            payload: Data to send in the webhook
        """
        await asyncio.sleep(3)  # 3 second delay
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    callback_url,
                    json=payload,
                    timeout=10.0
                )
                print(f"Webhook sent to {callback_url}, status: {response.status_code}")
            except Exception as e:
                print(f"Error sending webhook to {callback_url}: {e}")
