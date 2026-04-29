from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from chirper.api.dependencies import PasswordHasher, TokenService, UserRepo
from chirper.api.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from chirper.api.schemas.user import UserResponse
from chirper.application.auth.login_user import LoginUser, LoginUserCommand
from chirper.application.auth.register_user import RegisterUser, RegisterUserCommand
from chirper.application.exceptions.application_exceptions import AuthenticationError
from chirper.domain.exceptions.domain_exceptions import (
    DuplicateEmailError,
    DuplicateUsernameError,
    InvalidEmailError,
    InvalidUsernameError,
)

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
async def register(
    body: RegisterRequest,
    user_repo: UserRepo,
    password_hasher: PasswordHasher,
) -> UserResponse:
    use_case = RegisterUser(user_repo, password_hasher)
    try:
        result = await use_case.execute(
            RegisterUserCommand(
                username=body.username,
                email=str(body.email),
                password=body.password,
            )
        )
    except (InvalidEmailError, InvalidUsernameError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc
    except (DuplicateEmailError, DuplicateUsernameError) as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc

    return UserResponse(
        id=result.id,
        username=result.username,
        email=result.email,
        bio=result.bio,
        followers_count=result.followers_count,
        following_count=result.following_count,
        created_at=result.created_at,
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate and receive a JWT",
)
async def login(
    body: LoginRequest,
    user_repo: UserRepo,
    password_hasher: PasswordHasher,
    token_service: TokenService,
) -> TokenResponse:
    use_case = LoginUser(user_repo, password_hasher, token_service)
    try:
        result = await use_case.execute(
            LoginUserCommand(email=str(body.email), password=body.password)
        )
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    return TokenResponse(access_token=result.access_token, token_type=result.token_type)
