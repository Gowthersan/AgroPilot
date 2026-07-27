from __future__ import annotations

from fastapi import status

from app.core.exceptions import AppException
from app.core.observability import instrument_service
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserRead


@instrument_service
class AuthService:
    async def register(self, payload: RegisterRequest) -> AuthResponse:
        email = payload.email.lower()
        existing = await User.find_one(User.email == email)
        if existing is not None:
            raise AppException("Email already registered", status.HTTP_409_CONFLICT)

        user = User(
            full_name=payload.full_name,
            email=email,
            phone=payload.phone,
            location=payload.location,
            preferred_language=payload.preferred_language,
            password_hash=hash_password(payload.password),
        )
        await user.insert()
        return self._auth_response(user)

    async def login(self, payload: LoginRequest) -> AuthResponse:
        user = await User.find_one(User.email == payload.email.lower())
        if user is None or not verify_password(payload.password, user.password_hash):
            raise AppException("Invalid email or password", status.HTTP_401_UNAUTHORIZED)
        return self._auth_response(user)

    def refresh(self, user: User) -> TokenResponse:
        return TokenResponse(access_token=self._token_for_user(user))

    def to_user_read(self, user: User) -> UserRead:
        return UserRead(
            id=user.user_id,
            full_name=user.full_name,
            email=user.email,
            phone=user.phone,
            role=user.role,
            location=user.location,
            preferred_language=user.preferred_language,
            created_at=user.created_at,
        )

    def _auth_response(self, user: User) -> AuthResponse:
        return AuthResponse(access_token=self._token_for_user(user), user=self.to_user_read(user))

    def _token_for_user(self, user: User) -> str:
        return create_access_token(subject=user.user_id, extra_claims={"role": user.role})
