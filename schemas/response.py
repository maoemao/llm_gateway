from typing import List, Optional
from pydantic import BaseModel


class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChoiceMessage(BaseModel):
    role: str
    content: str


class Choice(BaseModel):
    message: ChoiceMessage
    finish_reason: str
    index: int = 0


class ChatCompletionResponse(BaseModel):
    id: str
    model: str
    choices: List[Choice]
    usage: Usage
    created: int


class StreamChoice(BaseModel):
    delta: Optional[ChoiceMessage] = None
    finish_reason: Optional[str] = None
    index: int = 0


class ChatCompletionStreamResponse(BaseModel):
    id: str
    model: str
    choices: List[StreamChoice]
    created: int


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class APIKeyResponse(BaseModel):
    id: int
    api_key: str
    name: str
    is_active: bool
    created_at: str
    expires_at: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    is_active: bool
