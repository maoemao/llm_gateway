import json


def generate_chat_completion_curl(
    api_key: str,
    model: str = "doubao",
    message: str = "你好",
    base_url: str = "http://localhost:8000",
) -> str:
    """生成 chat completions API 的 curl 命令示例"""

    request_body = {
        "model": model,
        "messages": [
            {"role": "user", "content": message}
        ],
        "stream": False,
        "max_tokens": 1024,
        "temperature": 0.7,
    }

    request_body_str = json.dumps(request_body, ensure_ascii=False)

    curl_command = f"""curl -X POST {base_url}/v1/chat/completions \\
  -H 'Authorization: Bearer {api_key}' \\
  -H 'Content-Type: application/json' \\
  -d '{request_body_str}'"""

    return curl_command


def generate_stream_chat_completion_curl(
    api_key: str,
    model: str = "doubao",
    message: str = "你好",
    base_url: str = "http://localhost:8000",
) -> str:
    """生成流式 chat completions API 的 curl 命令示例"""

    request_body = {
        "model": model,
        "messages": [
            {"role": "user", "content": message}
        ],
        "stream": True,
        "max_tokens": 1024,
        "temperature": 0.7,
    }

    request_body_str = json.dumps(request_body, ensure_ascii=False)

    curl_command = f"""curl -X POST {base_url}/v1/chat/completions \\
  -H 'Authorization: Bearer {api_key}' \\
  -H 'Content-Type: application/json' \\
  -d '{request_body_str}'"""

    return curl_command
