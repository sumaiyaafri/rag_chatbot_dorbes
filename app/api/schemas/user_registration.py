from pydantic import BaseModel, Field
from typing import  Annotated

class UserRegistrationRequest(BaseModel):
    name: Annotated[str, Field(..., description="The name of the user", min_length=2, max_length=100, example="John Doe")]
    email: Annotated[str, Field(..., description="The email of the user", pattern=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", example="john@example.com")]
    password: Annotated[str, Field(..., description="The password for the account", min_length=8, example="strongpassword123")]

    model_config = {
        "extra": "forbid",
        "json_schema_extra": {
            "example": {
                "name": "John Doe",
                "email": "john@example.com",
                "password": "strongpassword123"
            }
        }
    }


class UserRegistrationResponse(BaseModel):
    id: Annotated[
        str,
        Field(
            ...,
            description="The unique identifier of the user",
            example="123e4567e89b12d3a456"
        )
    ]

    model_config = {
        "extra": "forbid",
        "json_schema_extra": {  
            "example": {
                "id": "123e4567e89b12d3a456"
            }
        }
    }