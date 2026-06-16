from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from db.session import get_db
from db.models import User
from auth.dependencies import get_current_user
from schemas.request import LoginRequest, CreateAPIKeyRequest
from schemas.response import TokenResponse, APIKeyResponse, UserResponse
from services.user_service import UserService
from services.api_key_service import APIKeyService
from utils.curl_generator import generate_chat_completion_curl

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """用户登录"""
    user = await UserService.authenticate_user(db, request.email, request.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户已被禁用",
        )

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = UserService.create_access_token(
        data={"sub": user.id, "email": user.email},
        expires_delta=access_token_expires,
    )

    return TokenResponse(access_token=access_token)


@router.post("/register", response_model=UserResponse)
async def register(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """用户注册"""
    existing_user = await UserService.get_user_by_email(db, request.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册",
        )

    user = await UserService.create_user(
        db, request.email, request.password, request.email.split("@")[0]
    )

    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
    )


@router.post("/api-keys", response_model=APIKeyResponse)
async def create_api_key(
    request: CreateAPIKeyRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """创建 API Key"""
    api_key = await APIKeyService.create_api_key(
        db, current_user.id, request.name
    )

    curl_example = generate_chat_completion_curl(api_key.api_key, "doubao")

    return APIKeyResponse(
        id=api_key.id,
        api_key=api_key.api_key,
        name=api_key.name,
        is_active=api_key.is_active,
        created_at=api_key.created_at.isoformat(),
        expires_at=api_key.expires_at.isoformat() if api_key.expires_at else None,
        curl_example=curl_example,
    )


@router.get("/api-keys", response_model=list[APIKeyResponse])
async def list_api_keys(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取用户的 API Key 列表"""
    api_keys = await APIKeyService.get_api_keys_by_user(db, current_user.id)

    return [
        APIKeyResponse(
            id=key.id,
            api_key=key.api_key,
            name=key.name,
            is_active=key.is_active,
            created_at=key.created_at.isoformat(),
            expires_at=key.expires_at.isoformat() if key.expires_at else None,
            curl_example=generate_chat_completion_curl(key.api_key, "doubao"),
        )
        for key in api_keys
    ]


@router.delete("/api-keys/{api_key_id}")
async def delete_api_key(
    api_key_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除 API Key"""
    success = await APIKeyService.delete_api_key(db, api_key_id, current_user.id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API Key 不存在",
        )

    return {"message": "API Key deleted successfully"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
):
    """获取当前用户信息"""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        is_active=current_user.is_active,
    )
