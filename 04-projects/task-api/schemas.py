"""
Pydantic 数据模型 — 相当于 Go 的 Request/Response struct + validation

对比 Go:
  type CreateTaskRequest struct {
      Title       string `json:"title" validate:"required"`
      Description string `json:"description"`
  }

Pydantic 的 Field 同时做：json tag + 校验 + 文档
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ============================================
# 请求体（Request）
# ============================================

class TaskCreate(BaseModel):
    """创建任务请求"""

    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="任务标题",
        examples=["买牛奶"],
    )
    description: Optional[str] = Field(
        None, max_length=2000, description="任务描述"
    )


class TaskUpdate(BaseModel):
    """更新任务请求 — 所有字段可选，只传需要修改的"""

    title: Optional[str] = Field(
        None, min_length=1, max_length=200, description="任务标题"
    )
    description: Optional[str] = Field(
        None, max_length=2000, description="任务描述"
    )
    done: Optional[bool] = Field(None, description="是否完成")


# ============================================
# 响应体（Response）
# ============================================

class TaskResponse(BaseModel):
    """任务响应体"""

    id: int
    title: str
    description: Optional[str] = None
    done: bool
    created_at: datetime
    updated_at: datetime

    # 告诉 Pydantic 可以从 SQLAlchemy 模型转换
    model_config = {"from_attributes": True}


class TaskList(BaseModel):
    """分页列表响应"""

    items: list[TaskResponse]
    total: int


class ErrorResponse(BaseModel):
    """统一错误响应"""

    detail: str
    error_code: Optional[str] = None
