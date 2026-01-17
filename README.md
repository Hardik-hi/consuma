## Callback api

run command ```python tests/load/mock_callback.py```

### How to Run the server

run command ```.\venv\Scripts\Activate.ps1 uvicorn main:app --reload```

### How to Run load tests

run command ```.\venv\Scripts\Activate.ps1 locust -f tests/load/locustfile.py --host http://localhost:8000```
