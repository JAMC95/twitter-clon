from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status

from chirper.api.dependencies import CurrentUser, TweetRepo, UserRepo
from chirper.api.schemas.tweet import TweetCreateRequest, TweetResponse
from chirper.application.exceptions.application_exceptions import PermissionDeniedError
from chirper.application.tweets.create_tweet import CreateTweet, CreateTweetCommand
from chirper.application.tweets.delete_tweet import DeleteTweet, DeleteTweetCommand
from chirper.application.tweets.get_tweets import (
    GetGlobalTweets,
    GetGlobalTweetsCommand,
)
from chirper.domain.exceptions.domain_exceptions import (
    InvalidTweetContentError,
    TweetNotFoundError,
    UserNotFoundError,
)

router = APIRouter(prefix="/tweets", tags=["Tweets"])


@router.get("", response_model=list[TweetResponse], summary="Global tweet feed")
async def get_global_tweets(
    tweet_repo: TweetRepo,
    user_repo: UserRepo,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[TweetResponse]:
    use_case = GetGlobalTweets(tweet_repo, user_repo)
    results = await use_case.execute(GetGlobalTweetsCommand(limit=limit, offset=offset))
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


@router.post(
    "",
    response_model=TweetResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Publish a new tweet",
)
async def create_tweet(
    body: TweetCreateRequest,
    current_user: CurrentUser,
    tweet_repo: TweetRepo,
    user_repo: UserRepo,
) -> TweetResponse:
    use_case = CreateTweet(tweet_repo, user_repo)
    try:
        result = await use_case.execute(
            CreateTweetCommand(author_id=current_user.id, content=body.content)
        )
    except InvalidTweetContentError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc
    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return TweetResponse(
        id=result.id,
        content=result.content,
        author_id=result.author_id,
        author_username=result.author_username,
        created_at=result.created_at,
        likes_count=result.likes_count,
    )


@router.delete(
    "/{tweet_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete your own tweet",
)
async def delete_tweet(
    tweet_id: UUID,
    current_user: CurrentUser,
    tweet_repo: TweetRepo,
) -> None:
    use_case = DeleteTweet(tweet_repo)
    try:
        await use_case.execute(
            DeleteTweetCommand(tweet_id=tweet_id, requesting_user_id=current_user.id)
        )
    except TweetNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except PermissionDeniedError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)
        ) from exc
