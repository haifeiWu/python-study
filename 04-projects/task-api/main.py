"""
FastAPI 应用入口 — 相当于 Go 的 main.go + handler.go

对比 Go gin:
  r := gin.Default()
  r.GET("/tasks", listTasks)
  r.POST("/tasks", createTask)
  r.Run(":8000")
"""

from fastapi import Depends, FastAPI, Query, status
from sqlalchemy.orm import Session

from database import Base, engine, get_db
# SQLAlchemy 的 Base.metadata.create_all 需要 engine 参数
Engine = engine
from crud import create_task, delete_task, get_task, list_tasks, update_task
from schemas import ErrorResponse, TaskCreate, TaskList, TaskResponse, TaskUpdate

# 创建表（类似 GORM 的 AutoMigrate）
Base.metadata.create_all(bind=Engine)

app = FastAPI(
    title="任务管理 API",
    description="FastAPI 入门项目 — 对标 Go 的 gin/echo REST API",
    version="1.0.0",
)


# ============================================
# 路由（Handlers）— 对比 Go handler 函数
# ============================================


@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="创建任务",
)
def create_task_endpoint(data: TaskCreate, db: Session = Depends(get_db)):
    """
    创建新任务。

    - **title**: 任务标题（必填）
    - **description**: 任务描述（可选）
    """
    return create_task(db, data)


@app.get(
    "/tasks",
    response_model=TaskList,
    summary="获取任务列表",
)
def list_tasks_endpoint(
    skip: int = Query(0, ge=0, description="跳过条数"),
    limit: int = Query(20, ge=1, le=100, description="每页条数"),
    done: bool | None = Query(None, description="按完成状态筛选"),
    db: Session = Depends(get_db),
):
    """获取任务列表，支持分页和按状态筛选。"""
    tasks, total = list_tasks(db, skip=skip, limit=limit, done=done)
    return {"items": tasks, "total": total}


@app.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    summary="获取任务详情",
    responses={404: {"model": ErrorResponse}},
)
def get_task_endpoint(task_id: int, db: Session = Depends(get_db)):
    """根据 ID 获取单个任务详情。"""
    return get_task(db, task_id)


@app.put(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    summary="更新任务",
    responses={404: {"model": ErrorResponse}},
)
def update_task_endpoint(
    task_id: int, data: TaskUpdate, db: Session = Depends(get_db)
):
    """更新任务（局部更新，只传要修改的字段）。"""
    return update_task(db, task_id, data)


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="删除任务",
    responses={404: {"model": ErrorResponse}},
)
def delete_task_endpoint(task_id: int, db: Session = Depends(get_db)):
    """删除指定任务。"""
    delete_task(db, task_id)


# ============================================
# 启动入口
# ============================================

if __name__ == "__main__":
    import uvicorn

    # Go:  r.Run(":8000")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
