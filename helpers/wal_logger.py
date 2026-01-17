"""Write-Ahead Log (WAL) logger for thread-safe logging."""
import json
import threading
import time
from pathlib import Path
from typing import Dict, Any, List, Optional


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
    
    def read_all(self) -> List[Dict[str, Any]]:
        """
        Read all log entries from the WAL file (thread-safe).
        
        Returns:
            List of all log entries as dictionaries
        """
        entries = []
        
        with self._file_lock:
            try:
                if not self.log_file.exists():
                    return entries
                
                with open(self.log_file, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            try:
                                entry = json.loads(line)
                                entries.append(entry)
                            except json.JSONDecodeError:
                                # Skip invalid JSON lines
                                continue
            except Exception as e:
                print(f"Error reading from WAL: {e}")
        
        return entries
    
    def read_by_type(
        self,
        request_type: str,
        max_requests: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Read log entries filtered by type (thread-safe).
        
        Args:
            request_type: Type of request ("sync_payment" or "async_payment")
            max_requests: Maximum number of requests to return (None for all)
            
        Returns:
            List of log entries matching the type, limited by max_requests
        """
        all_entries = self.read_all()
        
        # Filter by type
        filtered_entries = [
            entry for entry in all_entries
            if entry.get("type") == request_type
        ]
        
        # Return last n entries if max_requests is specified
        if max_requests is not None and max_requests > 0:
            return filtered_entries[-max_requests:]
        
        return filtered_entries
    
    def read_by_request_id(self, request_id: str) -> Optional[Dict[str, Any]]:
        """
        Read log entries for a specific request_id (thread-safe).
        
        Returns the most recent entry for the given request_id.
        
        Args:
            request_id: The request ID to search for
            
        Returns:
            The most recent log entry for the request_id, or None if not found
        """
        all_entries = self.read_all()
        
        # Find all entries with matching request_id
        matching_entries = [
            entry for entry in all_entries
            if entry.get("request_id") == request_id
        ]
        
        if not matching_entries:
            return None
        
        # Return the most recent entry (last one in the list)
        return matching_entries[-1]