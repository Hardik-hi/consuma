from locust import HttpUser, task, between
import uuid


class PaymentUser(HttpUser):
    wait_time = between(1, 3)  # Simulate user wait time between requests (1-3 seconds)

    @task(1)  # Weight for sync tasks (e.g., 1 out of 2 total tasks)
    def test_sync_payment(self):
        """Test the /sync endpoint with a sample payload."""
        payload = {
            "amount": 1000,
            "currency": "USD",
            "payment_method": "card"
        }
        self.client.post("/sync", json=payload)

    @task(1)  # Weight for async tasks (e.g., 1 out of 2 total tasks)
    def test_async_payment(self):
        """Test the /async endpoint with a sample payload and callback URL."""
        payload = {
            "amount": 1000,
            "currency": "USD",
            "payment_method": "card",
            "callback_url": "http://localhost:8090/callback",  # Points to the mock callback server
            "idempotency_key": str(uuid.uuid4())  # Generate a unique key for each request
        }
        self.client.post("/async", json=payload)