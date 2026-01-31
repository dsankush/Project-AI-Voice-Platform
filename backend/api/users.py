"""
User and Team Management API endpoints
APIs 9-18: User CRUD, Team Management
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime
from models.user import User, UserRole
from models.team import Team, team_members
from services.auth_service import get_password_hash
from utils.database import get_db
from utils.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/users", tags=["Users & Teams"])


# ============================================================================
# PYDANTIC SCHEMAS (Request/Response Models)
# ============================================================================

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str]
    role: UserRole
    is_active: bool
    phone_number: Optional[str]
    company_name: Optional[str]
    created_at: datetime
    last_login: Optional[datetime]
    
    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    users: List[UserResponse]
    total: int
    page: int
    page_size: int


class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: Optional[str] = None
    role: UserRole = UserRole.USER
    phone_number: Optional[str] = None
    company_name: Optional[str] = None
    
    @field_validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    company_name: Optional[str] = None
    is_active: Optional[bool] = None


class UserRoleUpdate(BaseModel):
    role: UserRole


class TeamResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    owner_id: int
    created_at: datetime
    member_count: int
    
    class Config:
        from_attributes = True


class TeamCreate(BaseModel):
    name: str
    description: Optional[str] = None


class TeamUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class TeamMembersResponse(BaseModel):
    team_id: int
    team_name: str
    members: List[UserResponse]
    total_members: int


# ============================================================================
# API 9: GET /api/users/list - List All Users (Admin only)
# ============================================================================

@router.get("/list", response_model=UserListResponse)
def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(30, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search by email, username, or name"),
    role: Optional[UserRole] = Query(None, description="Filter by role"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """
    List all users with pagination and filters (Admin only)
    
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 30, max: 100)
    - **search**: Search by email, username, or full name
    - **role**: Filter by user role
    - **is_active**: Filter by active status
    """
    query = db.query(User)
    
    # Apply search filter
    if search:
        search_filter = or_(
            User.email.ilike(f"%{search}%"),
            User.username.ilike(f"%{search}%"),
            User.full_name.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    # Apply role filter
    if role:
        query = query.filter(User.role == role)
    
    # Apply active status filter
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    users = query.offset(offset).limit(page_size).all()
    
    return {
        "users": users,
        "total": total,
        "page": page,
        "page_size": page_size
    }


# ============================================================================
# API 10: GET /api/users/{user_id} - Get User Details
# ============================================================================

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get details of a specific user
    
    - Users can view their own details
    - Admins can view any user's details
    """
    # Check permissions
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this user"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


# ============================================================================
# API 11: POST /api/users/create - Create New User (Admin only)
# ============================================================================

@router.post("/create", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """
    Create a new user (Admin only)
    """
    # Check if email already exists
    existing_email = db.query(User).filter(User.email == user_data.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if username already exists
    existing_username = db.query(User).filter(User.username == user_data.username).first()
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    # Create new user
    new_user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        role=user_data.role,
        phone_number=user_data.phone_number,
        company_name=user_data.company_name,
        is_active=True
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user


# ============================================================================
# API 12: PUT /api/users/{user_id} - Update User
# ============================================================================

@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update user details
    
    - Users can update their own details
    - Admins can update any user's details
    """
    # Check permissions
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update fields
    update_data = user_data.model_dump(exclude_unset=True)
    
    # Check email uniqueness if being updated
    if "email" in update_data and update_data["email"] != user.email:
        existing_email = db.query(User).filter(User.email == update_data["email"]).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already in use"
            )
    
    # Check username uniqueness if being updated
    if "username" in update_data and update_data["username"] != user.username:
        existing_username = db.query(User).filter(User.username == update_data["username"]).first()
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
    
    for key, value in update_data.items():
        setattr(user, key, value)
    
    db.commit()
    db.refresh(user)
    
    return user


# ============================================================================
# API 13: DELETE /api/users/{user_id} - Delete User (Admin only)
# ============================================================================

@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """
    Delete a user (Admin only)
    
    Note: This is a hard delete. In production, consider soft delete instead.
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent deleting yourself
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    db.delete(user)
    db.commit()
    
    return {"message": "User deleted successfully", "user_id": user_id}


# ============================================================================
# API 14: PUT /api/users/{user_id}/role - Assign Role (Admin only)
# ============================================================================

@router.put("/{user_id}/role", response_model=UserResponse)
def assign_user_role(
    user_id: int,
    role_data: UserRoleUpdate,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """
    Assign or change user role (Admin only)
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent changing your own role
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change your own role"
        )
    
    user.role = role_data.role
    db.commit()
    db.refresh(user)
    
    return user


# ============================================================================
# API 15: GET /api/users/teams/list - List Teams
# ============================================================================

@router.get("/teams/list")
def list_teams(
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all teams
    
    - Regular users see teams they're members of
    - Admins see all teams
    """
    query = db.query(Team)
    
    # Non-admins only see their teams
    if current_user.role != UserRole.ADMIN:
        query = query.join(team_members).filter(team_members.c.user_id == current_user.id)
    
    total = query.count()
    
    offset = (page - 1) * page_size
    teams = query.offset(offset).limit(page_size).all()
    
    # Add member count to each team
    teams_with_count = []
    for team in teams:
        team_dict = {
            "id": team.id,
            "name": team.name,
            "description": team.description,
            "owner_id": team.owner_id,
            "created_at": team.created_at,
            "member_count": len(team.members)
        }
        teams_with_count.append(team_dict)
    
    return {
        "teams": teams_with_count,
        "total": total,
        "page": page,
        "page_size": page_size
    }


# ============================================================================
# API 16: POST /api/users/teams/create - Create Team
# ============================================================================

@router.post("/teams/create", status_code=status.HTTP_201_CREATED)
def create_team(
    team_data: TeamCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new team
    
    The creator automatically becomes the team owner and first member
    """
    # Check if team name already exists for this user
    existing_team = db.query(Team).filter(
        Team.name == team_data.name,
        Team.owner_id == current_user.id
    ).first()
    
    if existing_team:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have a team with this name"
        )
    
    # Create team
    new_team = Team(
        name=team_data.name,
        description=team_data.description,
        owner_id=current_user.id
    )
    
    db.add(new_team)
    db.flush()  # Flush to get the team ID
    
    # Add creator as first member
    new_team.members.append(current_user)
    
    db.commit()
    db.refresh(new_team)
    
    return {
        "id": new_team.id,
        "name": new_team.name,
        "description": new_team.description,
        "owner_id": new_team.owner_id,
        "created_at": new_team.created_at,
        "member_count": 1
    }


# ============================================================================
# API 17: PUT /api/users/teams/{team_id} - Update Team
# ============================================================================

@router.put("/teams/{team_id}")
def update_team(
    team_id: int,
    team_data: TeamUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update team details
    
    Only team owner or admins can update
    """
    team = db.query(Team).filter(Team.id == team_id).first()
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Check permissions
    if team.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only team owner or admins can update the team"
        )
    
    # Update fields
    update_data = team_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(team, key, value)
    
    db.commit()
    db.refresh(team)
    
    return {
        "id": team.id,
        "name": team.name,
        "description": team.description,
        "owner_id": team.owner_id,
        "updated_at": team.updated_at,
        "member_count": len(team.members)
    }


# ============================================================================
# API 18: DELETE /api/users/teams/{team_id} - Delete Team
# ============================================================================

@router.delete("/teams/{team_id}")
def delete_team(
    team_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a team
    
    Only team owner or admins can delete
    """
    team = db.query(Team).filter(Team.id == team_id).first()
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Check permissions
    if team.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only team owner or admins can delete the team"
        )
    
    db.delete(team)
    db.commit()
    
    return {"message": "Team deleted successfully", "team_id": team_id}


# ============================================================================
# BONUS APIs: Team Member Management
# ============================================================================

@router.get("/teams/{team_id}/members", response_model=TeamMembersResponse)
def get_team_members(
    team_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all members of a team
    """
    team = db.query(Team).filter(Team.id == team_id).first()
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Check if user is member or admin
    is_member = current_user in team.members or current_user.role == UserRole.ADMIN
    
    if not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must be a team member to view members"
        )
    
    return {
        "team_id": team.id,
        "team_name": team.name,
        "members": team.members,
        "total_members": len(team.members)
    }


@router.post("/teams/{team_id}/members/{user_id}")
def add_team_member(
    team_id: int,
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add a user to a team
    
    Only team owner or admins can add members
    """
    team = db.query(Team).filter(Team.id == team_id).first()
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Check permissions
    if team.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only team owner or admins can add members"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if already a member
    if user in team.members:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already a team member"
        )
    
    team.members.append(user)
    db.commit()
    
    return {"message": "User added to team successfully", "team_id": team_id, "user_id": user_id}


@router.delete("/teams/{team_id}/members/{user_id}")
def remove_team_member(
    team_id: int,
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Remove a user from a team
    
    Only team owner or admins can remove members
    """
    team = db.query(Team).filter(Team.id == team_id).first()
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found"
        )
    
    # Check permissions
    if team.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only team owner or admins can remove members"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Cannot remove owner
    if user.id == team.owner_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot remove team owner"
        )
    
    # Check if user is a member
    if user not in team.members:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not a team member"
        )
    
    team.members.remove(user)
    db.commit()
    
    return {"message": "User removed from team successfully", "team_id": team_id, "user_id": user_id}