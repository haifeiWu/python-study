"""
数据库配置 — 相当于 Go 的 gorm.DB 初始化
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# SQLite，简单方便，不用装数据库
# Go:  db, err := gorm.Open(sqlite.Open("tasks.db"), &gorm.Config{})
DATABASE_URL = "sqlite:///./tasks.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # SQLite 多线程支持
)

# Session 工厂 — 类似 Go 的 db.Session()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """所有模型的基类，相当于 GORM 的 Model 嵌入"""

    pass


def get_db():
    """FastAPI 依赖注入：每个请求获取一个数据库 session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
