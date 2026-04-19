from datetime import datetime, timezone
from typing import Annotated, Optional
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict, BeforeValidator
from bson import ObjectId

# Custom type for handling MongoDB ObjectId
# This converts the BSON ObjectId to a string when reading from DB, 
# and allows string inputs during model instantiation.
PyObjectId = Annotated[str, BeforeValidator(str)]

class UserRole(str, Enum):
    """Enumeration of user roles for RBAC (Role-Based Access Control)."""
    ADMIN = "admin"
    USER = "user"
    MANAGER = "manager"

class User(BaseModel):
    """
    Production-grade User model representing the database structure in MongoDB.
    
    Features:
    - Pydantic V2 implementation.
    - MongoDB ObjectId compatibility.
    - Automatic timestamping for audit trails.
    - Strict validation with field length and regex patterns.
    - Sensitivity management (hashed_password excluded from serialized output).
    - Support for Role-Based Access Control (RBAC).
    """
    # MongoDB internal ID, aliased to 'id' for clean JSON/API usage
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    
    # Core User Information
    full_name: str = Field(
        ..., 
        min_length=2, 
        max_length=100, 
        description="The user's legal full name"
    )
    email: str = Field(
        ..., 
        pattern=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$",
        description="Primary email address, must be unique across the system"
    )
    
    # Security - Excluded from serializations by default for safety
    hashed_password: str = Field(
        ..., 
        exclude=True, 
        description="Argon2 or BCrypt hashed password"
    )
    
    # Permissions and Account Status
    is_active: bool = Field(
        default=True, 
        description="Toggle to enable/disable user account"
    )
    role: UserRole = Field(
        default=UserRole.USER, 
        description="Functional role for authorization checks"
    )
    
    # Audit Trail & Metadata
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Timestamp of account creation"
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Timestamp of last update to user data"
    )
    last_login: Optional[datetime] = Field(
        default=None,
        description="Timestamp of the last successful authentication"
    )

    # Configuration for Pydantic and JSON behavior
    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        validate_assignment=True,
        json_schema_extra={
            "example": {
                "full_name": "John Doe",
                "email": "john.doe@example.com",
                "role": "user",
                "is_active": True,
                "created_at": "2024-01-01T12:00:00Z"
            }
        }
    )

    def to_mongo(self) -> dict:
        """
        Converts the Pydantic model to a dictionary suitable for MongoDB operations.
        Ensures the 'id' is mapped back to '_id' as an ObjectId.
        """
        data = self.model_dump(by_alias=True, exclude_none=True)
        if "_id" in data and data["_id"]:
            data["_id"] = ObjectId(data["_id"])
        elif "_id" in data:
            del data["_id"]
        return data

    @classmethod
    def from_mongo(cls, data: dict):
        """
        Utility to create a model instance from a MongoDB dictionary result.
        Handles the conversion of '_id' from ObjectId to string for Pydantic.
        """
        if not data:
            return None
        if "_id" in data:
            data["_id"] = str(data["_id"])
        return cls(**data)

# Collection name constant for repository usage
USER_COLLECTION = "users"
