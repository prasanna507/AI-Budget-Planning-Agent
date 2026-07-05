from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user_profile import UserProfile
from app.schemas.profile import ProfileCreateRequest, ProfileUpdateRequest


class ProfileService:

    @staticmethod
    def create_or_update(db: Session, user_id: int, data: ProfileCreateRequest) -> UserProfile:
        """Create or update a user's financial profile."""
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if profile:
            # Update existing
            for field, value in data.model_dump().items():
                setattr(profile, field, value)
        else:
            # Create new
            profile = UserProfile(user_id=user_id, **data.model_dump())
            db.add(profile)
        db.commit()
        db.refresh(profile)
        return profile

    @staticmethod
    def get_profile(db: Session, user_id: int) -> UserProfile:
        """Fetch user profile. Raises 404 if not found."""
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found. Please complete your financial profile first.",
            )
        return profile

    @staticmethod
    def delete_profile(db: Session, user_id: int) -> None:
        """Delete a user's profile."""
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )
        db.delete(profile)
        db.commit()
