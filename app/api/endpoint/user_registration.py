from fastapi import APIRouter
from app.api.schemas.user_registration import UserRegistrationRequest, UserRegistrationResponse
from app.service.user_registration import register_user

router = APIRouter()

@router.post("/register", response_model=UserRegistrationResponse)
async def register_user_endpoint(request: UserRegistrationRequest) -> UserRegistrationResponse:
    """
    Endpoint to register a new user.
    """
    return await register_user(request)