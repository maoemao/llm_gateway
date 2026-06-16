import pytest
from adapters.doubao import DoubaoAdapter
from adapters.deepseek import DeepSeekAdapter
from adapters.factory import AdapterFactory


class TestDoubaoAdapter:
    def test_transform_request(self):
        adapter = DoubaoAdapter("test-key")
        messages = [{"role": "user", "content": "Hello"}]
        result = adapter.transform_request(messages, model="doubao")

        assert result["messages"] == messages
        assert result["model"] == "doubao"
        assert result["temperature"] == 0.7

    def test_transform_response(self):
        adapter = DoubaoAdapter("test-key")
        response = {
            "id": "test-id",
            "model": "doubao",
            "choices": [
                {
                    "message": {"role": "assistant", "content": "Hi there!"},
                    "finish_reason": "stop",
                    "index": 0,
                }
            ],
            "usage": {
                "prompt_tokens": 5,
                "completion_tokens": 3,
                "total_tokens": 8,
            },
            "created": 1699999999,
        }

        result = adapter.transform_response(response)

        assert result["id"] == "test-id"
        assert result["model"] == "doubao"
        assert len(result["choices"]) == 1
        assert result["choices"][0]["message"]["content"] == "Hi there!"


class TestDeepSeekAdapter:
    def test_transform_request(self):
        adapter = DeepSeekAdapter("test-key")
        messages = [{"role": "user", "content": "Hello"}]
        result = adapter.transform_request(messages, model="deepseek-chat")

        assert result["messages"] == messages
        assert result["model"] == "deepseek-chat"
        assert result["temperature"] == 0.7

    def test_transform_response(self):
        adapter = DeepSeekAdapter("test-key")
        response = {
            "id": "test-id",
            "model": "deepseek-chat",
            "choices": [
                {
                    "message": {"role": "assistant", "content": "Hi there!"},
                    "finish_reason": "stop",
                    "index": 0,
                }
            ],
            "usage": {
                "prompt_tokens": 5,
                "completion_tokens": 3,
                "total_tokens": 8,
            },
            "created": 1699999999,
        }

        result = adapter.transform_response(response)

        assert result["id"] == "test-id"
        assert result["model"] == "deepseek-chat"
        assert len(result["choices"]) == 1


class TestAdapterFactory:
    def test_get_supported_models(self):
        models = AdapterFactory.get_supported_models()
        assert "doubao" in models
        assert "deepseek" in models

    def test_get_doubao_adapter(self):
        adapter = AdapterFactory.get_adapter("doubao")
        assert isinstance(adapter, DoubaoAdapter)

    def test_get_deepseek_adapter(self):
        adapter = AdapterFactory.get_adapter("deepseek")
        assert isinstance(adapter, DeepSeekAdapter)

    def test_get_unsupported_model(self):
        with pytest.raises(ValueError):
            AdapterFactory.get_adapter("unsupported-model")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
