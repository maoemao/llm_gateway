from typing import Any, Dict
from adapters.factory import AdapterFactory


class GatewayService:
    """网关服务"""

    @staticmethod
    async def chat_completions(
        model: str,
        messages: list,
        stream: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """处理对话补全请求"""
        adapter = AdapterFactory.get_adapter(model)

        if stream:
            return adapter.stream_chat_completions(messages, model, **kwargs)
        else:
            return await adapter.chat_completions(messages, model, **kwargs)

    @staticmethod
    def get_supported_models() -> list:
        """获取支持的模型列表"""
        return AdapterFactory.get_supported_models()
