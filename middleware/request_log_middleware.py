import time
import uuid
from datetime import datetime
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from db.session import AsyncSessionLocal
from db.models import RequestLog
from utils.logger import logger


class RequestLogMiddleware(BaseHTTPMiddleware):
    """请求日志记录中间件"""

    EXCLUDED_PATHS = [
        "/docs",
        "/openapi.json",
        "/redoc",
    ]

    async def dispatch(self, request: Request, call_next):
        """处理请求并记录日志"""
        path = request.url.path

        if any(path.startswith(excluded) for excluded in self.EXCLUDED_PATHS):
            return await call_next(request)

        trace_id = str(uuid.uuid4())
        request.state.trace_id = trace_id
        start_time = time.time()

        try:
            body = await request.body()
            request_body_str = body.decode("utf-8") if body else ""
        except Exception:
            request_body_str = ""

        response = await call_next(request)

        duration = time.time() - start_time
        status_code = response.status_code

        api_key = getattr(request.state, "api_key", None)
        user_id = getattr(request.state, "user_id", None)
        api_key_id = getattr(request.state, "api_key_id", None)

        model = "unknown"
        message_content = ""
        try:
            if request_body_str:
                import json
                body_json = json.loads(request_body_str)
                model = body_json.get("model", "unknown")
                messages = body_json.get("messages", [])
                if messages and len(messages) > 0:
                    last_message = messages[-1]
                    message_content = last_message.get("content", "")[:100]
        except Exception:
            pass

        log_data = {
            "trace_id": trace_id,
            "user_id": user_id,
            "api_key_id": api_key_id,
            "model": model,
            "message_content": message_content,
            "status_code": status_code,
            "duration": round(duration, 3),
            "path": path,
        }

        logger.info("request_completed", **log_data)

        if api_key_id and user_id:
            try:
                async with AsyncSessionLocal() as db:
                    log_entry = RequestLog(
                        user_id=user_id,
                        api_key_id=api_key_id,
                        model=model,
                        request_body=request_body_str[:1000],
                        status_code=status_code,
                        duration=duration,
                    )
                    db.add(log_entry)
                    await db.commit()
            except Exception as e:
                logger.error("failed_to_save_request_log", error=str(e))

        return response
