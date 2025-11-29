from datetime import datetime
from typing import Any, Dict, Tuple, Union

def parse_timestamp(ts_string: str) -> Union[datetime, None]:
    """
    Parses ISO 8601 timestamp string to datetime object.
    
    Args:
        ts_string (str): The timestamp string (e.g., '2025-01-15T10:30:00Z').
        
    Returns:
        datetime or None: The parsed datetime object or None if parsing fails.
    """
    try:
        # Handle "Z" for UTC which older Python versions might struggle with
        ts_string = ts_string.replace('Z', '+00:00')
        return datetime.fromisoformat(ts_string)
    except (ValueError, TypeError):
        return None

def validate_log_entry(entry: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validates if a log entry has all required fields and correct types.
    
    Args:
        entry (dict): The log entry to validate.
        
    Returns:
        tuple: (bool, str) -> (is_valid, error_message)
    """
    required_fields = {
        'timestamp': str,
        'endpoint': str,
        'method': str,
        'response_time_ms': (int, float),
        'status_code': int,
        'user_id': str,
        'request_size_bytes': (int, float),
        'response_size_bytes': (int, float)
    }

    if not isinstance(entry, dict):
        return False, "Entry is not a dictionary"

    for field, expected_type in required_fields.items():
        if field not in entry:
            return False, f"Missing field: {field}"
        
        value = entry[field]
        if not isinstance(value, expected_type):
            return False, f"Invalid type for {field}"
            
        if isinstance(value, (int, float)) and value < 0:
            return False, f"Negative value for {field}"

    if parse_timestamp(entry['timestamp']) is None:
        return False, "Invalid timestamp format"

    return True, ""