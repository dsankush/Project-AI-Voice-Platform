"""
FastAPI dependencies for authentication and authorization
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from datetime import datetime
from functools import wraps
from typing import List
from dotenv import load_dotenv
import os

# Import database utilities
from utils.database import get_db

# Load environment variables
load_dotenv()

security = HTTPBearer()

# Load JWT settings from environment
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

# Validate SECRET_KEY is loaded
if not SECRET_KEY:
    raise ValueError("JWT_SECRET_KEY not found in environment variables!")

print(f"✅ JWT_SECRET_KEY loaded: {SECRET_KEY[:20]}...")  # Print first 20 chars for debugging


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get current authenticated user from JWT token"""
    
    # Import User here to avoid circular import
    from models.user import User
    
    try:
        token = credentials.credentials
        
        # Decode JWT token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id_str: str = payload.get("sub")
        
        if user_id_str is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Convert to int
        user_id = int(user_id_str)
        
    except (JWTError, ValueError) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Could not validate credentials: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user from database
    user = db.query(User).filter(User.id == user_id).first()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    
    return user


async def get_current_admin_user(
    current_user = Depends(get_current_user)
):
    """Get current user and verify they are an admin"""
    
    # Import UserRole here to avoid circular import
    from models.user import UserRole
    
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    
    return current_user


def require_role(allowed_roles: List):
    """
    Dependency to check if user has required role
    Usage: current_user = Depends(require_role([UserRole.ADMIN]))
    """
    def role_checker(current_user = Depends(get_current_user)):
        # Import UserRole here to avoid circular import
        from models.user import UserRole
        
        # Convert string roles to UserRole enums if needed
        role_enums = []
        for role in allowed_roles:
            if isinstance(role, str):
                role_enums.append(UserRole(role))
            else:
                role_enums.append(role)
        
        if current_user.role not in role_enums:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[role.value for role in role_enums]}"
            )
        
        return current_user
    
    return role_checker


def require_admin(current_user = Depends(get_current_admin_user)):
    """
    Shortcut dependency for admin-only routes
    Usage: current_user = Depends(require_admin)
    """
    return current_user