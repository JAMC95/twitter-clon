from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from chirper.api.dependencies import CurrentUser, FollowRepo, TweetRepo, UserRepo
from chirper.api.schemas.tweet import TweetResponse
from chirper.application.social.follow_user import FollowUser, FollowUserCommand
from chirper.application.social.get_feed import GetFeed, GetFeedCommand
from chirper.domain.exceptions.domain_exceptions import (
    AlreadyFollowingError,
    UnauthorizedError,
    UserNotFoundError,
)

router = APIRouter(tags=["Social"])


@router.post(
    "/users/{username}/follow",
    status_code=status.HTTP_200_OK,
    summary="Follow a user",
)
async def follow_user(
    username: str,
    current_user: CurrentUser,
    user_repo: UserRepo,
    follow_repo: FollowRepo,
) -> dict[str, str]:
    use_case = FollowUser(user_repo, follow_repo)
    try:
        await use_case.execute(
            FollowUserCommand(follower_id=current_user.id, target_username=username)
        )
    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except AlreadyFollowingError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc
    except UnauthorizedError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc

    return {"detail": f"You are now following {username}"}


@router.get(
    "/feed",
    response_model=list[TweetResponse],
    summary="Personalised timeline",
)
async def get_feed(
    current_user: CurrentUser,
    tweet_repo: TweetRepo,
    user_repo: UserRepo,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[TweetResponse]:
    use_case = GetFeed(tweet_repo, user_repo)
    results = await use_case.execute(
        GetFeedCommand(user_id=current_user.id, limit=limit, offset=offset)
    )
    return [
        TweetResponse(
            id=r.id,
            content=r.content,
            author_id=r.author_id,
            author_username=r.author_username,
            created_at=r.created_at,
            likes_count=r.likes_count,
        )
        for r in results
    ]
