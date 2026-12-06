# 代码阅读指南

本文档帮助开发者快速理解 LLM Gateway 项目的代码结构和核心实现。

---

## 目录

1. [快速入门](#快速入门)
2. [项目架构总览](#项目架构总览)
3. [核心模块详解](#核心模块详解)
4. [请求处理流程](#请求处理流程)
5. [设计模式与扩展点](#设计模式与扩展点)
6. [调试技巧](#调试技巧)

---

## 快速入门

### 第一步：了解整体架构

先阅读这 3 个文件，建立全局认知：

| 顺序 | 文件 | 作用 | 阅读时间 |
|------|------|------|---------|
| 1 | [README.md](file:///Users/maogee/Documents/trae_projects/llm_gateway/README.md) | 项目功能与使用说明 | 5 分钟 |
| 2 | [main.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/main.py) | 应用入口，路由注册，中间件挂载 | 10 分钟 |
| 3 | [config.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/config.py) | 配置管理，所有环境变量 | 5 分钟 |

### 第二步：理解核心数据流

按调用顺序阅读：

1. [middleware/api_key_middleware.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/middleware/api_key_middleware.py) - API Key 验证中间件
2. [services/gateway_service.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/services/gateway_service.py) - 网关服务，核心业务逻辑
3. [adapters/factory.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/adapters/factory.py) - 适配器工厂
4. [adapters/base.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/adapters/base.py) - 适配器基类（接口契约）

### 第三步：深入具体实现

选择一个具体适配器阅读：
- 豆包适配器：[adapters/doubao.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/adapters/doubao.py)
- DeepSeek 适配器：[adapters/deepseek.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/adapters/deepseek.py)

---

## 项目架构总览

### 架构图

```
                    ┌─────────────────┐
                    │   FastAPI App   │
                    │   (main.py)     │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │ Middleware│  │  Auth    │  │ Gateway  │
        │  Layer   │  │  Router  │  │  Router  │
        └────┬─────┘  └────┬─────┘  └────┬─────┘
             │             │             │
             ▼             ▼             ▼
        ┌──────────────────────────────────────┐
        │           Services 层                │
        │  (业务逻辑编排，不感知具体模型)       │
        └──────────────────┬───────────────────┘
                           │
                           ▼
        ┌──────────────────────────────────────┐
        │        Adapters 适配层               │
        │  (适配器模式，统一不同大模型接口)     │
        └───────┬───────────────┬──────────────┘
                ▼               ▼
        ┌──────────────┐ ┌──────────────┐
        │  Doubao      │ │  DeepSeek    │
        │  Adapter     │ │  Adapter     │
        └──────────────┘ └──────────────┘
```

### 分层职责

| 层级 | 目录 | 职责 | 包含文件 |
|------|------|------|---------|
| **入口层** | 根目录 | 应用启动、路由注册、中间件挂载 | `main.py`, `config.py` |
| **中间件层** | `middleware/` | 请求前置处理（认证、日志） | `api_key_middleware.py`, `request_log_middleware.py` |
| **路由层** | `auth/` | HTTP 接口定义与参数解析 | `router.py` |
| **服务层** | `services/` | 业务逻辑编排 | `gateway_service.py`, `user_service.py`, `api_key_service.py` |
| **适配层** | `adapters/` | 多模型接口统一（适配器模式） | `base.py`, `factory.py`, `doubao.py`, `deepseek.py` |
| **数据层** | `db/` | 数据库模型与会话管理 | `models.py`, `session.py`, `base.py` |
| **Schema层** | `schemas/` | 请求/响应数据结构 | `request.py`, `response.py` |
| **工具层** | `utils/` | 通用工具函数 | `logger.py`, `curl_generator.py` |
| **测试** | `tests/` | 单元测试 | `test_adapters.py` |

---

## 核心模块详解

### 1. 适配器层（最核心设计）

#### 基类 - LLMAdapter

**文件**：[adapters/base.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/adapters/base.py)

**作用**：定义所有大模型适配器必须实现的统一接口。

**关键方法**：
- `chat_completions()` - 非流式对话补全
- `stream_chat_completions()` - 流式对话补全
- `transform_request()` - 请求格式转换
- `transform_response()` - 响应格式转换

**设计意图**：
使用抽象基类（ABC）定义契约，确保所有适配器行为一致，上层服务层无需关心底层模型差异。

#### 工厂类 - AdapterFactory

**文件**：[adapters/factory.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/adapters/factory.py)

**作用**：根据模型名称创建对应的适配器实例。

**关键方法**：
- `get_adapter(model)` - 获取适配器实例
- `register_adapter(model, adapter_class)` - 注册新适配器（扩展用）
- `get_supported_models()` - 获取支持的模型列表

**设计模式**：简单工厂模式

**添加新模型的步骤**：
1. 创建新适配器类，继承 `LLMAdapter`
2. 在 `_adapters` 字典中注册
3. 在 `_config_map` 中添加配置

### 2. 网关服务层

**文件**：[services/gateway_service.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/services/gateway_service.py)

**作用**：业务逻辑编排，连接路由层和适配层。

**关键方法**：
- `chat_completions()` - 处理对话补全请求（自动判断流式/非流式）
- `get_supported_models()` - 获取支持的模型列表

**设计特点**：
- 服务层完全不感知具体模型，只通过 `AdapterFactory` 获取适配器
- 流式和非流式在同一入口处理，自动分发

### 3. 中间件层

#### API Key 中间件

**文件**：[middleware/api_key_middleware.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/middleware/api_key_middleware.py)

**作用**：验证请求中的 API Key，保护 `/v1/chat/completions` 等接口。

**工作流程**：
1. 从 `Authorization: Bearer <api_key>` 中提取 API Key
2. 查询数据库验证 API Key 是否有效
3. 将用户信息注入 request.state，供下游使用
4. 白名单路径（如 `/auth`, `/docs`）跳过验证

#### 请求日志中间件

**文件**：[middleware/request_log_middleware.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/middleware/request_log_middleware.py)

**作用**：记录每个请求的详细信息，用于审计和排查。

**记录内容**：
- 请求 ID（trace_id）
- 用户 ID、API Key ID
- 请求路径、方法、耗时
- 状态码、错误信息

### 4. 认证模块

**目录**：[auth/](file:///Users/maogee/Documents/trae_projects/llm_gateway/auth)

**文件**：
- `router.py` - 认证相关接口
- `dependencies.py` - FastAPI 依赖注入（JWT 验证、API Key 验证）

**认证体系**：
```
用户登录 (邮箱+密码) → JWT Token → 管理 API Key
API Key → 调用大模型接口
```

两种认证方式：
1. **JWT Token** - 用于管理操作（创建/删除 API Key）
2. **API Key** - 用于调用大模型接口

### 5. 数据库层

**目录**：[db/](file:///Users/maogee/Documents/trae_projects/llm_gateway/db)

**模型**：
- `User` - 用户表（邮箱、密码哈希、用户名）
- `APIKey` - API Key 表（key、名称、用户关联）
- `RequestLog` - 请求日志表（请求详情、耗时、状态）

**技术栈**：SQLAlchemy 2.0 + AsyncIO + SQLite

---

## 请求处理流程

### 流程 1：用户登录

```
POST /auth/login
    ↓
[auth/router.py] login()
    ↓ 验证邮箱密码
[services/user_service.py] authenticate_user()
    ↓ 生成 JWT
返回 access_token
```

### 流程 2：创建 API Key

```
POST /auth/api-keys
    ↓
[中间件] JWT 验证（获取当前用户）
    ↓
[auth/router.py] create_api_key()
    ↓
[services/api_key_service.py] create_api_key()
    ↓ 生成随机 key，存入数据库
返回 api_key + curl_example
```

### 流程 3：调用大模型（核心流程）

```
POST /v1/chat/completions
    ↓
[中间件 1] RequestLogMiddleware - 记录请求开始
    ↓
[中间件 2] APIKeyMiddleware - 验证 API Key
    ↓
[main.py] chat_completions() 路由函数
    ↓
[services/gateway_service.py] chat_completions()
    ↓ 根据 model 名称
[adapters/factory.py] get_adapter(model)
    ↓ 创建对应适配器
[adapter] chat_completions() / stream_chat_completions()
    ↓ 调用第三方大模型 API
返回统一格式的响应
    ↓
[中间件 1] RequestLogMiddleware - 记录请求结束
```

---

## 设计模式与扩展点

### 1. 适配器模式（Adapter Pattern）

**位置**：`adapters/` 目录

**用途**：将不同大模型的 API 接口转换为统一的接口。

**为什么重要**：这是本项目的核心架构模式，支持多模型接入的关键。

### 2. 工厂模式（Factory Pattern）

**位置**：[adapters/factory.py](file:///Users/maogee/Documents/trae_projects/llm_gateway/adapters/factory.py)

**用途**：根据模型名称动态创建适配器实例。

### 3. 中间件模式（Middleware Pattern）

**位置**：`middleware/` 目录

**用途**：横切关注点（认证、日志）与业务逻辑分离。

### 4. 依赖注入（Dependency Injection）

**位置**：FastAPI Depends

**用途**：数据库会话、当前用户等通过依赖注入获取。

### 主要扩展点

| 扩展点 | 位置 | 扩展方式 |
|--------|------|---------|
| 新增大模型 | `adapters/` | 新增适配器类，注册到工厂 |
| 新增接口 | `main.py` 或 `auth/router.py` | 添加路由函数 |
| 新增中间件 | `middleware/` | 创建中间件类，在 main.py 中挂载 |
| 新增服务 | `services/` | 添加服务类 |
| 新增数据库表 | `db/models.py` | 添加模型类 |

---

## 调试技巧

### 1. 查看日志

所有日志使用结构化 JSON 格式输出到控制台。关键日志点：

- 应用启动：`application_started`
- 数据库初始化：`database_initialized`
- 默认用户创建：`default_user_created`
- 请求开始/结束：`request_started` / `request_completed`
- 错误日志：`chat_completion_error` 等

### 2. 调试适配器

在适配器中添加调试日志，查看转换前后的数据格式：
```python
logger.debug("request_transformed", request_data=request_data)
```

### 3. API 文档调试

启动服务后访问 http://localhost:8000/docs，直接在浏览器中测试接口。

### 4. 常用调试路径

| 问题 | 排查路径 |
|------|---------|
| 认证失败 | 中间件 → dependencies → user_service |
| 模型调用失败 | gateway_service → factory → adapter |
| 数据库问题 | db/session → db/models |
| 配置问题 | config.py → .env 文件 |

---

## 阅读路径推荐

### 初级开发者（1-2 天）

1. `main.py` - 了解整体结构
2. `config.py` - 了解配置方式
3. `adapters/base.py` - 理解核心接口
4. `adapters/doubao.py` - 看一个具体实现
5. `services/gateway_service.py` - 看业务编排

### 中级开发者（半天）

1. 按"请求处理流程"顺读代码
2. 重点理解适配器模式的实现
3. 查看中间件的实现方式

### 高级开发者（1-2 小时）

1. 先看架构图（本文档）
2. 快速浏览各层关键文件
3. 重点关注扩展点和设计模式

---

## 相关文档

- [README.md](file:///Users/maogee/Documents/trae_projects/llm_gateway/README.md) - 项目介绍与使用指南
- [.trae/documents/llm_gateway_plan.md](file:///Users/maogee/Documents/trae_projects/llm_gateway/.trae/documents/llm_gateway_plan.md) - 原始实施计划
