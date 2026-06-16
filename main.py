from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Request, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from db.base import Base
from db.session import engine, get_db
from db.models import APIKey as APIKeyModel
from middleware.api_key_middleware import APIKeyMiddleware
from middleware.request_log_middleware import RequestLogMiddleware
from auth.router import router as auth_router
from auth.dependencies import get_current_api_key
from schemas.request import ChatCompletionRequest
from schemas.response import ChatCompletionResponse
from services.gateway_service import GatewayService
from services.api_key_service import APIKeyService
from utils.logger import logger


async def init_db():
    """初始化数据库"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("database_initialized")


async def init_default_user():
    """初始化默认用户"""
    from db.session import AsyncSessionLocal
    from services.user_service import UserService

    try:
        async with AsyncSessionLocal() as db:
            existing_user = await UserService.get_user_by_email(db, "admin@qq.com")
            if not existing_user:
                await UserService.create_user(db, "admin@qq.com", "1234qwer", "Admin")
                logger.info("default_user_created", email="admin@qq.com")
    except Exception as e:
        logger.warning("failed_to_create_default_user", error=str(e))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("application_starting")
    await init_db()
    await init_default_user()
    logger.info("application_started")
    yield
    logger.info("application_shutdown")


app = FastAPI(
    title="LLM Gateway API",
    description="大模型网关 - 统一接口访问多种大模型",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(RequestLogMiddleware)
app.add_middleware(APIKeyMiddleware)

app.include_router(auth_router)


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "LLM Gateway API",
        "version": "1.0.0",
        "docs": "/docs",
        "supported_models": GatewayService.get_supported_models(),
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.post("/v1/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(
    request: ChatCompletionRequest,
    api_key_record: APIKeyModel = Depends(get_current_api_key),
    db: AsyncSession = Depends(get_db),
):
    """对话补全接口"""
    try:
        result = await GatewayService.chat_completions(
            model=request.model,
            messages=[msg.dict() for msg in request.messages],
            stream=request.stream,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            top_p=request.top_p,
            frequency_penalty=request.frequency_penalty,
            presence_penalty=request.presence_penalty,
        )

        return result

    except Exception as e:
        logger.error("chat_completion_error", error=str(e), model=request.model)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"请求失败: {str(e)}",
        )


@app.post("/v1/chat/completions/stream")
async def chat_completions_stream(
    request: ChatCompletionRequest,
    api_key_record: APIKeyModel = Depends(get_current_api_key),
):
    """流式对话补全接口"""
    try:
        stream_response = await GatewayService.chat_completions(
            model=request.model,
            messages=[msg.dict() for msg in request.messages],
            stream=True,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        )

        return StreamingResponse(
            stream_response,
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Request-ID": getattr(request.state, "trace_id", ""),
            },
        )

    except Exception as e:
        logger.error("chat_completion_stream_error", error=str(e), model=request.model)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"请求失败: {str(e)}",
        )


@app.get("/v1/models")
async def list_models():
    """获取支持的模型列表"""
    models = GatewayService.get_supported_models()
    return {
        "models": [
            {
                "id": model,
                "object": "model",
                "created": 1699999999,
                "owned_by": "llm-gateway",
            }
            for model in models
        ]
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.GATEWAY_HOST,
        port=settings.GATEWAY_PORT,
        reload=True,
    )
