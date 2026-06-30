"""
业务逻辑层 — 相当于 Go 的 service 层

对比 Go:
  func (s *TaskService) Create(ctx context.Context, req *CreateTaskRequest) (*Task, error) {
      task := &Task{Title: req.Title, Description: req.Description}
      result := s.db.Create(task)
      if result.Error != nil {
          return nil, fmt.Errorf("create task: %w", result.Error)
      }
      return task, nil
  }
"""

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models import Task
from schemas import TaskCreate, TaskUpdate


def create_task(db: Session, data: TaskCreate) -> Task:
    """创建任务"""
    task = Task(title=data.title, description=data.description)
    db.add(task)
    db.commit()
    db.refresh(task)  # 刷新以获取数据库生成的值（id, created_at）
    return task


def list_tasks(
    db: Session, *, skip: int = 0, limit: int = 20, done: bool | None = None
) -> tuple[list[Task], int]:
    """获取任务列表，支持分页和筛选"""
    query = select(Task)

    if done is not None:
        query = query.where(Task.done == done)

    # 获取总数
    count_query = select(func.count()).select_from(Task)
    if done is not None:
        count_query = count_query.where(Task.done == done)
    total = db.scalar(count_query) or 0

    # 分页查询
    tasks = (
        db.execute(query.order_by(Task.created_at.desc()).offset(skip).limit(limit))
        .scalars()
        .all()
    )

    return list(tasks), total


def get_task(db: Session, task_id: int) -> Task:
    """根据 ID 获取任务"""
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"任务不存在: {task_id}",
        )
    return task


def update_task(db: Session, task_id: int, data: TaskUpdate) -> Task:
    """更新任务"""
    task = get_task(db, task_id)

    # 只更新有值的字段
    # Go: 反射或逐个 if != nil 判断
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int) -> None:
    """删除任务"""
    task = get_task(db, task_id)
    db.delete(task)
    db.commit()
