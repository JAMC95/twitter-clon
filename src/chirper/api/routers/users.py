from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from chirper.api.dependencies import UserRepo
from chirper.api.schemas.user import UserPublicResponse
from chirper.application.users.get_profile import GetUserProfile, GetUserProfileCommand
from chirper.domain.exceptions.domain_exceptions import UserNotFoundError

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/{username}", response_model=UserPublicResponse, summary="Get user profile"
)
async def get_user_profile(
    username: str,
    user_repo: UserRepo,
) -> UserPublicResponse:
    use_case = GetUserProfile(user_repo)
    try:
        result = await use_case.execute(GetUserProfileCommand(username=username))
    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return UserPublicResponse(
        id=result.id,
        username=result.username,
        bio=result.bio,
        followers_count=result.followers_count,
        following_count=result.following_count,
        created_at=result.created_at,
    )
