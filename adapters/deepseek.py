import json
from typing import Any, AsyncIterator, Dict
import httpx

from adapters.base import LLMAdapter


class DeepSeekAdapter(LLMAdapter):
    """DeepSeek 大模型适配器"""

    def __init__(self, api_key: str, base_url: str = "https://api.deepseek.com"):
        super().__init__(api_key, base_url)

    def transform_request(self, messages: list, **kwargs) -> Dict[str, Any]:
        """转换请求格式为 DeepSeek API 格式"""
        return {
            "messages": messages,
            "model": kwargs.get("model", "deepseek-chat"),
            "stream": kwargs.get("stream", False),
            "max_tokens": kwargs.get("max_tokens", 1024),
            "temperature": kwargs.get("temperature", 0.7),
        }

    def transform_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """转换 DeepSeek API 响应为统一格式"""
        return {
            "id": response.get("id", ""),
            "model": response.get("model", "deepseek-chat"),
            "choices": [
                {
                    "message": {
                        "role": choice.get("message", {}).get("role", "assistant"),
                        "content": choice.get("message", {}).get("content", ""),
                    },
                    "finish_reason": choice.get("finish_reason", "stop"),
                    "index": choice.get("index", 0),
                }
                for choice in response.get("choices", [])
            ],
            "usage": response.get("usage", {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
            }),
            "created": response.get("created", 0),
        }

    async def chat_completions(
        self,
        messages: list,
        model: str = "deepseek-chat",
        **kwargs
    ) -> Dict[str, Any]:
        """非流式对话补全"""
        request_body = self.transform_request(messages, model=model, **kwargs)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.base_url}/v1/chat/completions",
                json=request_body,
                headers=headers,
            )
            response.raise_for_status()
            result = response.json()

        return self.transform_response(result)

    async def stream_chat_completions(
        self,
        messages: list,
        model: str = "deepseek-chat",
        **kwargs
    ) -> AsyncIterator[str]:
        """流式对话补全"""
        request_body = self.transform_request(
            messages, model=model, stream=True, **kwargs
        )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/v1/chat/completions",
                json=request_body,
                headers=headers,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data = line[6:]
                        if data == "[DONE]":
                            break
                        yield f"data: {data}\n\n"
