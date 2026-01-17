"""Write-Ahead Log (WAL) logger for thread-safe logging."""
import json
import threading
import time
from pathlib import Path
from typing import Dict, Any


class WALLogger:
    """Thread-safe Write-Ahead Log logger."""
    
    _instance = None
    _lock = threading.Lock()
    _file_lock = threading.Lock()  # Separate lock for file operations
    
    def __new__(cls):
        """Singleton pattern to ensure one logger instance."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(WALLogger, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize the WAL logger."""
        if self._initialized:
            return
        
        # Get the project root (parent of helpers directory)
        project_root = Path(__file__).parent.parent
        self.logs_dir = project_root / "logs"
        self.logs_dir.mkdir(exist_ok=True)
        
        self.log_file = self.logs_dir / "consuma_requests.WAL"
        self._initialized = True
    
    def write(self, data: Dict[str, Any]) -> None:
        """
        Write a log entry to the WAL file (thread-safe).
        
        Args:
            data: Dictionary containing the log entry data
        """
        # Ensure data is JSON serializable
        log_entry = json.dumps(data, ensure_ascii=False, default=str)
        
        with self._file_lock:
            try:
                with open(self.log_file, "a", encoding="utf-8") as f:
                    f.write(log_entry + "\n")
                    f.flush()  # Ensure data is written immediately
            except Exception as e:
                # Log error but don't break the application
                print(f"Error writing to WAL: {e}")
    
    def log_request(
        self,
        request_id: str,
        request_type: str,
        payload: Dict[str, Any],
        status: str,
        timestamp: float = None
    ) -> None:
        """
        Log a payment request with the standard format.
        
        Args:
            request_id: Unique identifier for the request
            request_type: Type of request ("sync_payment" or "async_payment")
            payload: The request payload
            status: Status of the request ("processing", "succeeded", "failed")
            timestamp: Unix timestamp (defaults to current time)
        """
        if timestamp is None:
            timestamp = time.time()
        
        log_data = {
            "request_id": request_id,
            "type": request_type,
            "payload": payload,
            "status": status,
            "timestamp": timestamp
        }
        
        self.write(log_data)
