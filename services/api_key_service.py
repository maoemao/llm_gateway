import secrets
from datetime import datetime
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import APIKey
from services.user_service import UserService


class APIKeyService:
    """API Key 服务"""

    @staticmethod
    def generate_api_key() -> str:
        """生成 API Key"""
        return f"sk-{secrets.token_urlsafe(32)}"

    @staticmethod
    async def create_api_key(
        db: AsyncSession,
        user_id: int,
        name: str,
        expires_at: Optional[datetime] = None,
    ) -> APIKey:
        """创建 API Key"""
        api_key = APIKey(
            user_id=user_id,
            api_key=APIKeyService.generate_api_key(),
            name=name,
            is_active=True,
            expires_at=expires_at,
        )
        db.add(api_key)
        await db.commit()
        await db.refresh(api_key)
        return api_key

    @staticmethod
    async def get_api_key_by_key(
        db: AsyncSession, api_key: str
    ) -> Optional[APIKey]:
        """根据 API Key 获取记录"""
        result = await db.execute(
            select(APIKey).where(APIKey.api_key == api_key)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_api_keys_by_user(
        db: AsyncSession, user_id: int
    ) -> List[APIKey]:
        """获取用户的所有 API Key"""
        result = await db.execute(
            select(APIKey).where(APIKey.user_id == user_id)
        )
        return list(result.scalars().all())

    @staticmethod
    async def validate_api_key(
        db: AsyncSession, api_key: str
    ) -> Optional[APIKey]:
        """验证 API Key"""
        api_key_record = await APIKeyService.get_api_key_by_key(db, api_key)
        if not api_key_record:
            return None
        if not api_key_record.is_active:
            return None
        if api_key_record.expires_at and api_key_record.expires_at < datetime.utcnow():
            return None
        return api_key_record

    @staticmethod
    async def delete_api_key(db: AsyncSession, api_key_id: int, user_id: int) -> bool:
        """删除 API Key"""
        result = await db.execute(
            select(APIKey).where(
                APIKey.id == api_key_id, APIKey.user_id == user_id
            )
        )
        api_key = result.scalar_one_or_none()
        if api_key:
            await db.delete(api_key)
            await db.commit()
            return True
        return False

    @staticmethod
    async def deactivate_api_key(db: AsyncSession, api_key_id: int, user_id: int) -> bool:
        """停用 API Key"""
        result = await db.execute(
            select(APIKey).where(
                APIKey.id == api_key_id, APIKey.user_id == user_id
            )
        )
        api_key = result.scalar_one_or_none()
        if api_key:
            api_key.is_active = False
            await db.commit()
            return True
        return False
