from typing import Dict, Type
from adapters.base import LLMAdapter
from adapters.doubao import DoubaoAdapter
from adapters.deepseek import DeepSeekAdapter
from config import settings


class AdapterFactory:
    """适配器工厂，根据模型类型创建对应适配器实例"""

    _adapters: Dict[str, Type[LLMAdapter]] = {
        "doubao": DoubaoAdapter,
        "deepseek": DeepSeekAdapter,
    }

    _config_map: Dict[str, Dict[str, str]] = {
        "doubao": {
            "api_key": settings.DOUBAO_API_KEY,
            "base_url": settings.DOUBAO_API_BASE_URL,
        },
        "deepseek": {
            "api_key": settings.DEEPSEEK_API_KEY,
            "base_url": settings.DEEPSEEK_API_BASE_URL,
        },
    }

    @classmethod
    def get_adapter(cls, model: str) -> LLMAdapter:
        """根据模型类型获取适配器实例"""
        model_lower = model.lower()

        if model_lower not in cls._adapters:
            raise ValueError(f"不支持的模型: {model}")

        adapter_class = cls._adapters[model_lower]
        config = cls._config_map[model_lower]

        return adapter_class(
            api_key=config["api_key"],
            base_url=config["base_url"],
        )

    @classmethod
    def register_adapter(cls, model: str, adapter_class: Type[LLMAdapter]):
        """注册新的适配器"""
        cls._adapters[model.lower()] = adapter_class

    @classmethod
    def get_supported_models(cls) -> list:
        """获取支持的模型列表"""
        return list(cls._adapters.keys())
