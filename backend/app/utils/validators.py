"""
Validation utilities.
Created by UOIONHHC
"""
import re
from typing import Optional

def validate_date(date_string: str) -> bool:
    """Validate ISO 8601 date format."""
    pattern = r'^\d{4}-\d{2}-\d{2}$'
    return bool(re.match(pattern, date_string))

def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_variable_value(value: str, dtype: Optional[str] = None, regex: Optional[str] = None) -> bool:
    """Validate variable value against type and regex."""
    if dtype == "date":
        return validate_date(value)
    elif dtype == "email":
        return validate_email(value)
    elif regex:
        return bool(re.match(regex, value))
    return True

