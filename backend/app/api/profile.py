from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.profile import ProfileCreateRequest, ProfileResponse
from app.services.profile_service import ProfileService
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/profile", tags=["User Profile"])


@router.post("", response_model=ProfileResponse, status_code=201)
def create_or_update_profile(
    data: ProfileCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create or update the authenticated user's financial profile."""
    return ProfileService.create_or_update(db, current_user.id, data)


@router.get("", response_model=ProfileResponse)
def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get the authenticated user's financial profile."""
    return ProfileService.get_profile(db, current_user.id)


@router.delete("", status_code=204)
def delete_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete the authenticated user's financial profile."""
    ProfileService.delete_profile(db, current_user.id)
