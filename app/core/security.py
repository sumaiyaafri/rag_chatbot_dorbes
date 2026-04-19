import bcrypt
from app.core.logger import logger

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain text password against its hashed version using bcrypt.
    """
    try:
        # Convert password and hash to bytes for comparison
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), 
            hashed_password.encode("utf-8")
        )
    except (ValueError, TypeError) as e:
        logger.error(f"Password verification failed: {e}")
        return False

def get_password_hash(password: str) -> str:
    """
    Generate a secure bcrypt hash of a plain text password.
    
    Note: bcrypt has a 72-character limit for the plain text password.
    Any characters beyond 72 are typically ignored by the algorithm.
    """
    try:
        # bcrypt.hashpw expects bytes for both password and salt
        pwd_bytes = password.encode("utf-8")
        
        # gensalt() generates a salt with 12 rounds by default (production ready)
        # 12 rounds is a good balance between security and performance
        salt = bcrypt.gensalt(rounds=12)
        
        hashed = bcrypt.hashpw(pwd_bytes, salt)
        
        # Convert back to string for clean storage in MongoDB
        return hashed.decode("utf-8")
    except Exception as e:
        logger.error(f"Password hashing error: {e}")
        raise
