# filepath: server/models/base.py
from . import db

class BaseModel(db.Model):
    __abstract__ = True
    
    @staticmethod
    def validate_string_length(field_name, value, min_length=2, allow_none=False):
        if value is None:
            if allow_none:
                return value
            else:
                raise ValueError(f"{field_name} cannot be empty")
        
        if not isinstance(value, str):
            raise ValueError(f"{field_name} must be a string")
            
        if len(value.strip()) < min_length:
            raise ValueError(f"{field_name} must be at least {min_length} characters")
            
        return value

    @staticmethod
    def validate_age(age):
        if age is None:
            return age
        if not isinstance(age, int):
            raise ValueError("Age must be an integer")
        if age < 0 or age > 20:
            raise ValueError("Age must be between 0 and 20")
        return age