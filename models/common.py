from pydantic import BaseModel, Field
from typing import Any
from bson import ObjectId

class PyObjectId(str):
    """Lets Pydantic serialize MongoDB ObjectId as a plain string."""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if isinstance(v, ObjectId):
            return str(v)
        if isinstance(v, str):
            return v
        raise ValueError(f"Not a valid ObjectId: {v}")