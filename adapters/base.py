from abc import ABC, abstractmethod
from typing import Any, AsyncIterator, Dict


class LLMAdapter(ABC):
    """适配器基类，定义统一接口契约"""

    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url

    @abstractmethod
    async def chat_completions(
        self,
        messages: list,
        model: str,
        **kwargs
    ) -> Dict[str, Any]:
        """非流式对话补全"""
        pass

    @abstractmethod
    async def stream_chat_completions(
        self,
        messages: list,
        model: str,
        **kwargs
    ) -> AsyncIterator[str]:
        """流式对话补全"""
        pass

    @abstractmethod
    def transform_request(self, messages: list, **kwargs) -> Dict[str, Any]:
        """转换请求格式"""
        pass

    @abstractmethod
    def transform_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """转换响应格式"""
        pass
