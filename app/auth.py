"""
Optional authentication module
This is a placeholder for future authentication features
"""
from typing import Optional
from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext
from app.config_loader import get_config

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token"""
    config = get_config()
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=config.get("security.access_token_expire_minutes", 30)
        )
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        config.get("security.secret_key", "your-secret-key"),
        algorithm=config.get("security.algorithm", "HS256")
    )
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """Verify and decode a JWT token"""
    config = get_config()
    try:
        payload = jwt.decode(
            token,
            config.get("security.secret_key", "your-secret-key"),
            algorithms=[config.get("security.algorithm", "HS256")]
        )
        return payload
    except JWTError:
        return None

