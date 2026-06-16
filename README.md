# LLM Gateway - 大模型网关

统一接口访问多种大模型（豆包、DeepSeek），支持用户认证、API Key 管理和请求日志记录。

## 功能特性

- **多模型支持**：支持豆包大模型（Doubao）和 DeepSeek 大模型
- **统一接口**：提供 OpenAI 兼容的 API 接口
- **用户认证**：基于邮箱和密码的用户登录系统
- **API Key 管理**：生成和管理 API Key，支持可复制的 curl 命令
- **请求日志**：记录每个用户的请求，支持日志查询
- **中间件**：API Key 验证和请求日志记录中间件
- **可扩展架构**：适配器模式，方便接入更多大模型

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

编辑 `.env` 文件，配置您的 API Key：

```env
DOUBAO_API_KEY=your_doubao_api_key_here
DEEPSEEK_API_KEY=your_deepseek_api_key_here
SECRET_KEY=your-secret-key-here
```

### 3. 初始化数据库

```bash
python init_db.py
```

默认用户：
- 邮箱：admin@qq.com
- 密码：1234qwer

### 4. 启动服务

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

或

```bash
python main.py
```

### 5. 访问 API 文档

打开浏览器访问：http://localhost:8000/docs

## 使用指南

### 1. 登录获取 Token

```bash
curl -X POST http://localhost:8000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"admin@qq.com","password":"1234qwer"}'
```

响应：
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer"
}
```

### 2. 创建 API Key

使用获取的 Token 创建 API Key：

```bash
curl -X POST http://localhost:8000/auth/api-keys \
  -H 'Authorization: Bearer YOUR_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"name":"my-api-key"}'
```

响应包含可复制的 curl 命令示例：
```json
{
  "id": 1,
  "api_key": "sk-xxxxxxxxxxxx",
  "name": "my-api-key",
  "curl_example": "curl -X POST http://localhost:8000/v1/chat/completions ..."
}
```

### 3. 调用大模型

使用生成的 API Key 调用大模型：

```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H 'Authorization: Bearer YOUR_API_KEY' \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "doubao",
    "messages": [
      {"role": "user", "content": "你好"}
    ]
  }'
```

## API 文档

### 认证接口

- `POST /auth/login` - 用户登录
- `POST /auth/register` - 用户注册
- `POST /auth/api-keys` - 创建 API Key
- `GET /auth/api-keys` - 获取 API Key 列表
- `DELETE /auth/api-keys/{id}` - 删除 API Key
- `GET /auth/me` - 获取当前用户信息

### 大模型接口

- `POST /v1/chat/completions` - 对话补全
- `GET /v1/models` - 获取支持的模型列表

## 项目结构

```
llm_gateway/
├── main.py                  # FastAPI 应用入口
├── config.py                # 配置管理
├── db/                     # 数据库相关
│   ├── base.py
│   ├── session.py
│   └── models.py
├── adapters/               # 适配器层
│   ├── base.py
│   ├── doubao.py
│   ├── deepseek.py
│   └── factory.py
├── schemas/               # Pydantic 模型
├── services/              # 业务逻辑层
├── auth/                 # 认证相关
├── middleware/           # 中间件
├── utils/                # 工具函数
└── tests/                # 测试文件
```

## 测试

运行单元测试：

```bash
pytest tests/ -v
```

运行集成测试：

```bash
python test_complete.py
```

## 扩展指南

### 添加新的大模型

1. 在 `adapters/` 目录创建新的适配器类，继承 `LLMAdapter`
2. 在 `AdapterFactory` 中注册新适配器
3. 在配置中添加新模型的 API Key 和端点

示例：

```python
# adapters/new_model.py
class NewModelAdapter(LLMAdapter):
    def __init__(self, api_key: str, base_url: str):
        super().__init__(api_key, base_url)

    # 实现必要的方法...

# adapters/factory.py
AdapterFactory._adapters["newmodel"] = NewModelAdapter
```

## 数据库

使用 SQLite 数据库，数据库文件：`llm_gateway.db`

包含以下表：
- `users` - 用户表
- `api_keys` - API Key 表
- `request_logs` - 请求日志表

## 日志

日志记录包括：
- 应用启动/关闭日志
- 请求日志（用户、模型、消息、耗时等）
- 错误日志

日志以结构化 JSON 格式输出到控制台。

## 技术栈

- **框架**：FastAPI
- **数据库**：SQLAlchemy 2.0 + SQLite
- **认证**：JWT + API Key
- **密码哈希**：bcrypt
- **HTTP 客户端**：httpx
- **日志**：structlog

## License

MIT License
