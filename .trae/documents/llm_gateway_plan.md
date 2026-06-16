# 大模型网关实现计划

## 一、项目概述

用户需要实现一个大模型网关系统，所有大模型流量通过该网关转发，支持：
- 豆包大模型（Doubao）
- DeepSeek 大模型
- 可扩展的适配层设计，方便后续接入其他大模型
- 内置用户系统：登录、API Key 管理
- **用户交互式登录（提供邮箱和密码）**
- **API Key 生成时提供可复制的 curl 命令示例**
- **测试环境使用 localhost 域名**
- API Key 中间件验证
- 请求日志记录（记录每个用户发送的信息）
- 数据库：SQLite

## 二、技术栈选择

| 技术 | 选型 | 理由 |
|------|------|------|
| 语言 | Python 3.11+ | 生态成熟，AI/ML 领域首选，异步支持好 |
| 框架 | FastAPI | 高性能，自动生成 API 文档，支持异步 |
| HTTP 客户端 | httpx | 异步 HTTP 客户端，支持流式响应 |
| 配置管理 | pydantic-settings | 类型安全的配置管理 |
| ORM | SQLAlchemy 2.0 | 异步 ORM，支持 SQLite |
| 密码哈希 | passlib | 安全的密码哈希库 |
| API Key | uuid + base64 | 生成安全的 API Key |
| 日志 | structlog | 结构化日志，便于追踪 |
| 测试 | pytest | Python 主流测试框架 |

## 三、架构设计

### 3.1 核心模式：适配器模式（Adapter Pattern）

采用适配器模式统一不同大模型的 API 接口，对外提供统一的网关接口。

```
┌─────────────────────────────────────────────────────────────┐
│                     Middleware Layer                       │
│  ┌──────────────────┐  ┌──────────────────────┐           │
│  │ API Key Middleware│ │ Request Log Middleware│           │
│  └────────┬─────────┘  └──────────┬───────────┘           │
└───────────┼────────────────────────┼───────────────────────┘
            │                        │
            ▼                        ▼
┌─────────────────────────────────────────────────────────────┐
│                      API Gateway Layer                      │
│  /v1/chat/completions  (统一接口)                           │
│  /auth/login           (用户登录)                           │
│  /auth/api-keys        (API Key 管理)                       │
└─────────────────────────────┬───────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     Adapter Layer                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ DoubaoAdapter│  │DeepSeekAdapter│ │   ... (扩展)     │  │
│  └──────┬───────┘  └──────┬───────┘  └────────┬─────────┘  │
│         │                 │                   │            │
└─────────┼─────────────────┼───────────────────┼─────────────┘
          │                 │                   │
          ▼                 ▼                   ▼
   ┌───────────┐    ┌───────────┐       ┌───────────┐
   │  Doubao   │    │ DeepSeek  │       │  Other    │
   │   API     │    │    API    │       │   LLM     │
   └───────────┘    └───────────┘       └───────────┘
```

### 3.2 请求处理流程

```
请求 → API Key Middleware → Request Log Middleware → API Handler → Adapter → LLM API
                            │
                            ↓
                       日志记录
                       (用户、消息、时间、响应)
```

### 3.3 核心组件

| 组件 | 职责 |
|------|------|
| `GatewayAPI` | 对外暴露统一的 RESTful API |
| `LLMAdapter` | 适配器基类，定义统一接口契约 |
| `DoubaoAdapter` | 豆包大模型适配实现 |
| `DeepSeekAdapter` | DeepSeek 大模型适配实现 |
| `AdapterFactory` | 适配器工厂，根据模型类型创建对应适配器 |
| `UserService` | 用户登录、认证服务 |
| `APIKeyService` | API Key 生成、验证服务 |
| `APIKeyMiddleware` | API Key 验证中间件 |
| `RequestLogMiddleware` | 请求日志记录中间件 |
| `DBManager` | 数据库连接和会话管理 |
| `Config` | 配置管理 |

## 四、文件结构

```
llm_gateway/
├── main.py                    # 入口文件，FastAPI 应用
├── config.py                  # 配置管理
├── db/
│   ├── __init__.py
│   ├── base.py                # 数据库基类
│   ├── session.py             # 数据库会话管理
│   └── models.py              # ORM 模型定义
├── adapters/
│   ├── __init__.py
│   ├── base.py                # 适配器基类
│   ├── doubao.py              # 豆包适配器
│   ├── deepseek.py            # DeepSeek 适配器
│   └── factory.py             # 适配器工厂
├── schemas/
│   ├── __init__.py
│   ├── request.py             # 请求体模型
│   └── response.py            # 响应体模型
├── services/
│   ├── __init__.py
│   ├── gateway_service.py     # 网关核心服务
│   ├── user_service.py        # 用户服务
│   └── api_key_service.py     # API Key 服务
├── auth/
│   ├── __init__.py
│   ├── dependencies.py        # 认证依赖
│   └── router.py              # 认证路由
├── middleware/
│   ├── __init__.py
│   ├── api_key_middleware.py  # API Key 验证中间件
│   └── request_log_middleware.py  # 请求日志记录中间件
├── utils/
│   ├── __init__.py
│   ├── logger.py              # 日志工具
│   └── curl_generator.py      # curl 命令生成工具（新增）
├── tests/
│   ├── __init__.py
│   └── test_adapters.py       # 适配器测试
├── requirements.txt           # 依赖清单
└── .env                       # 环境变量
```

## 五、数据库设计

### 5.1 users 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| email | VARCHAR(255) | 邮箱，唯一 |
| hashed_password | VARCHAR(255) | 密码哈希 |
| full_name | VARCHAR(255) | 全名 |
| is_active | BOOLEAN | 是否激活 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 5.2 api_keys 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| user_id | INTEGER | 用户 ID，外键 |
| api_key | VARCHAR(255) | API Key，唯一 |
| name | VARCHAR(100) | Key 名称 |
| is_active | BOOLEAN | 是否激活 |
| created_at | DATETIME | 创建时间 |
| expires_at | DATETIME | 过期时间（可选） |

### 5.3 request_logs 表（新增）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| user_id | INTEGER | 用户 ID，外键 |
| api_key_id | INTEGER | API Key ID，外键 |
| model | VARCHAR(50) | 使用的模型 |
| request_body | TEXT | 请求体内容 |
| response_body | TEXT | 响应体内容（可选） |
| status_code | INTEGER | HTTP 状态码 |
| duration | FLOAT | 请求耗时（秒） |
| created_at | DATETIME | 创建时间 |

## 六、API 设计

### 6.1 认证接口

**POST /auth/login** (用户交互式登录)

请求体：
```json
{
  "email": "admin@qq.com",
  "password": "1234qwer"
}
```

响应体：
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer"
}
```

**POST /auth/api-keys**

请求体：
```json
{
  "name": "my-api-key"
}
```

响应体：
```json
{
  "id": 1,
  "api_key": "sk-xxxxxxxxxxxx",
  "name": "my-api-key",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "expires_at": null,
  "curl_example": "curl -X POST http://localhost:8000/v1/chat/completions \\\n  -H 'Authorization: Bearer sk-xxxxxxxxxxxx' \\\n  -H 'Content-Type: application/json' \\\n  -d '{\"model\": \"doubao\", \"messages\": [{\"role\": \"user\", \"content\": \"你好\"}]}'"
}
```

**GET /auth/api-keys**

响应体：
```json
[
  {
    "id": 1,
    "api_key": "sk-xxxxxxxxxxxx",
    "name": "my-api-key",
    "is_active": true,
    "created_at": "2024-01-01T00:00:00",
    "expires_at": null,
    "curl_example": "curl -X POST http://localhost:8000/v1/chat/completions \\\n  -H 'Authorization: Bearer sk-xxxxxxxxxxxx' \\\n  -H 'Content-Type: application/json' \\\n  -d '{\"model\": \"doubao\", \"messages\": [{\"role\": \"user\", \"content\": \"你好\"}]}'"
  }
]
```

**DELETE /auth/api-keys/{api_key_id}**

响应体：
```json
{
  "message": "API Key deleted successfully"
}
```

### 6.2 大模型接口

**POST /v1/chat/completions**

请求头：
```
Authorization: Bearer {api_key}
```

请求体：
```json
{
  "model": "doubao" | "deepseek",
  "messages": [
    {"role": "user", "content": "你好"}
  ],
  "stream": false,
  "max_tokens": 1024,
  "temperature": 0.7
}
```

响应体：
```json
{
  "id": "chatcmpl-xxx",
  "model": "doubao",
  "choices": [
    {
      "message": {"role": "assistant", "content": "你好！有什么可以帮你的？"},
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 20,
    "total_tokens": 30
  },
  "created": 1699999999
}
```

## 七、中间件设计

### 7.1 API Key 中间件

- 拦截所有请求（排除 `/auth/*` 和 `/docs` 等公共接口）
- 从 `Authorization` 请求头提取 API Key
- 在数据库中验证 API Key 的有效性
- 将验证通过的用户信息注入到请求上下文
- 无效 API Key 返回 401 错误

### 7.2 请求日志中间件

- 记录请求开始时间
- 提取请求体中的关键信息（模型、消息内容摘要）
- 记录响应状态码和耗时
- 将日志写入数据库（request_logs 表）
- 同时打印到控制台（结构化日志）

日志输出格式示例：
```json
{
  "level": "INFO",
  "timestamp": "2024-01-01T00:00:00",
  "user_id": 1,
  "user_email": "admin@qq.com",
  "api_key_id": 1,
  "model": "doubao",
  "message_content": "你好",
  "status_code": 200,
  "duration": 0.5,
  "trace_id": "abc-123"
}
```

## 八、实现步骤

### 步骤 1：项目初始化

- 创建项目目录结构
- 创建 `requirements.txt`

### 步骤 2：配置管理

- 创建 `config.py`，使用 `pydantic-settings`
- 支持环境变量配置各模型的 API Key 和端点

### 步骤 3：数据库配置

- 创建数据库连接和会话管理
- 定义 ORM 模型（users, api_keys, request_logs）
- 创建初始化数据库脚本

### 步骤 4：Schema 定义

- 创建请求体和响应体的 Pydantic 模型
- 定义统一的消息格式
- **在 APIKeyResponse 中添加 curl_example 字段**

### 步骤 5：适配器基类

- 创建 `LLMAdapter` 抽象基类
- 定义核心方法：`chat_completions()`、`stream_chat_completions()`

### 步骤 6：豆包适配器实现

- 实现 `DoubaoAdapter`
- 处理豆包 API 的请求/响应格式转换
- 支持流式和非流式调用

### 步骤 7：DeepSeek 适配器实现

- 实现 `DeepSeekAdapter`
- 处理 DeepSeek API 的请求/响应格式转换
- 支持流式和非流式调用

### 步骤 8：适配器工厂

- 创建 `AdapterFactory`
- 根据模型类型动态创建适配器实例

### 步骤 9：用户服务

- 创建 `UserService`
- 实现用户登录、认证逻辑
- 默认用户 admin@qq.com / 1234qwer

### 步骤 10：API Key 服务

- 创建 `APIKeyService`
- 实现 API Key 生成、验证、管理逻辑
- **生成可复制的 curl 命令示例（使用 localhost 域名）**
- 将 curl_example 添加到 API Key 响应中

### 步骤 11：API Key 中间件（新增）

- 创建 `APIKeyMiddleware`
- 实现 API Key 验证逻辑
- 注入用户信息到请求上下文

### 步骤 12：请求日志中间件（新增）

- 创建 `RequestLogMiddleware`
- 实现请求日志记录
- 写入数据库并打印控制台

### 步骤 13：认证依赖

- 创建认证依赖函数
- API Key 验证中间件

### 步骤 14：网关服务

- 创建 `GatewayService`
- 封装适配器调用逻辑
- 统一异常处理

### 步骤 15：API 层

- 创建 FastAPI 应用
- 注册中间件
- 实现认证路由和大模型接口
- 支持流式响应（SSE）

### 步骤 16：日志和监控

- 配置结构化日志
- 添加请求追踪 ID

### 步骤 17：curl 命令生成工具（新增）

- 创建 `utils/curl_generator.py`
- 实现 `generate_chat_completion_curl()` 函数
- 生成可复制的 curl 命令示例（使用 localhost 域名）
- 支持多种模型选择

### 步骤 18：测试

- 编写适配器单元测试
- 确保各组件独立可测试

## 九、配置示例

```python
# config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Doubao Config
    DOUBAO_API_KEY: str
    DOUBAO_API_BASE_URL: str = "https://api.doubao.com"
    
    # DeepSeek Config
    DEEPSEEK_API_KEY: str
    DEEPSEEK_API_BASE_URL: str = "https://api.deepseek.com"
    
    # Gateway Config
    GATEWAY_HOST: str = "0.0.0.0"
    GATEWAY_PORT: int = 8000
    
    # Database Config
    DATABASE_URL: str = "sqlite+aiosqlite:///./llm_gateway.db"
    
    # Auth Config
    SECRET_KEY: str = "your-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Log Config
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
```

## 十、扩展指南

接入新模型只需：
1. 在 `adapters/` 目录创建新的适配器类（继承 `LLMAdapter`）
2. 在 `AdapterFactory` 中注册新适配器
3. 在配置中添加新模型的 API Key 和端点

## 十一、风险与注意事项

| 风险 | 处理方式 |
|------|----------|
| 各模型 API 格式差异 | 使用适配器模式统一转换 |
| API Key 泄露 | 使用环境变量管理，禁止硬编码 |
| 流式响应兼容性 | 使用统一的 SSE 格式输出 |
| 网络超时 | 设置合理的超时时间和重试机制 |
| 并发请求 | FastAPI 原生支持异步并发 |
| API Key 安全 | 使用强随机数生成，定期轮换 |
| 请求日志存储 | 定期清理旧日志，避免数据库过大 |

## 十二、依赖清单

```
fastapi==0.104.1
uvicorn==0.24.0
httpx==0.25.2
pydantic-settings==2.1.0
sqlalchemy==2.0.23
aiosqlite==0.19.0
passlib[bcrypt]==1.7.4
python-jose[cryptography]==3.3.0
structlog==23.2.0
sse-starlette==1.8.2
python-dotenv==1.0.0
pytest==7.4.3
```
