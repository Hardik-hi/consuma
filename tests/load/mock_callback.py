"""Mock callback server to simulate webhook reception for load testing."""
from fastapi import FastAPI, Request
import uvicorn
import logging

# Set up logging to capture webhook payloads
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

@app.post("/callback")
async def mock_callback(request: Request):
    """Mock endpoint to receive and log webhook payloads from WebhookService."""
    payload = await request.json()
    logger.info(f"Received webhook payload: {payload}")
    # Simulate a successful response (as expected by WebhookService)
    return {"status": "received"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8090)