## Design and architecture considerations:

- Resiliency: used exponential retry without jitter, considering the simple use case
- Malicious callback url check: added whitelisting in a JSON file
- Async order preserved with the help of processed_at timestamp (since locally deployed, can use db/MQ coordinated timestamp in case of cluster deployment)
- State preserved in log file (db setup/distro cache preferred for prod); request api reads from log file

PS: Used cursor for coding, architecture and design devised by self

## How to Run

### Callback api

run command ```python tests/load/mock_callback.py```

### How to Run the server

run command ```.\venv\Scripts\Activate.ps1 uvicorn main:app --reload```

### How to Run load tests

run command ```.\venv\Scripts\Activate.ps1 locust -f tests/load/locustfile.py --host http://localhost:8000```
