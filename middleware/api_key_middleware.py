from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


class APIKeyMiddleware(BaseHTTPMiddleware):
    """API Key 验证中间件"""

    EXCLUDED_PATHS = [
        "/auth/login",
        "/auth/register",
        "/docs",
        "/openapi.json",
        "/redoc",
        "/",
    ]

    async def dispatch(self, request: Request, call_next):
        """处理请求"""
        path = request.url.path

        if any(path.startswith(excluded) for excluded in self.EXCLUDED_PATHS):
            return await call_next(request)

        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return JSONResponse(
                status_code=401,
                content={"detail": "缺少 Authorization 头"},
            )

        if not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=401,
                content={"detail": "无效的 Authorization 格式"},
            )

        api_key = auth_header[7:]
        request.state.api_key = api_key

        return await call_next(request)
