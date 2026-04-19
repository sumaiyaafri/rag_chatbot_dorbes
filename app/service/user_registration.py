from fastapi import HTTPException, status
from app.api.schemas.user_registration import UserRegistrationRequest, UserRegistrationResponse
from app.model.user import User, USER_COLLECTION
from app.db.connection import get_database
from app.core.security import get_password_hash
from app.core.logger import logger

async def register_user(request: UserRegistrationRequest) -> UserRegistrationResponse:
    """
    Business logic to register a new user in the system.
    - Validates uniqueness of email.
    - Hashes password.
    - Persists user to MongoDB.
    """
    db = get_database()
    collection = db[USER_COLLECTION]
    
    # 1. Check if user already exists (Uniqueness constraint)
    existing_user = await collection.find_one({"email": request.email})
    if existing_user:
        logger.warning(f"Registration attempt failed: Email '{request.email}' already exists.")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address is already registered."
        )
    
    # 2. Securely hash the plain text password
    try:
        hashed_password = get_password_hash(request.password)
    except Exception as e:
        logger.error(f"Password hashing failed for {request.email}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error securing user credentials."
        )
    
    # 3. Initialize the User model
    new_user = User(
        full_name=request.name,
        email=request.email,
        hashed_password=hashed_password
    )
    
    # 4. Save the user document to MongoDB
    try:
        user_dict = new_user.to_mongo()
        result = await collection.insert_one(user_dict)
        
        user_id = str(result.inserted_id)
        logger.info(f"User registration successful: {request.email} (ID: {user_id})")
        
        return UserRegistrationResponse(id=user_id)
        
    except Exception as e:
        logger.error(f"Database insertion failed for user {request.email}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not complete registration due to a database error."
        )