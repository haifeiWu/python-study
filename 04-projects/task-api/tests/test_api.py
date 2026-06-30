"""
集成测试 — 使用 pytest + httpx（对比 Go 的 httptest）

Go 测试示例：
  func TestCreateTask(t *testing.T) {
      body := `{"title":"test"}`
      w := httptest.NewRecorder()
      req := httptest.NewRequest("POST", "/tasks", strings.NewReader(body))
      r.ServeHTTP(w, req)
      assert.Equal(t, 201, w.Code)
  }
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from main import app

# ============================================
# 使用独立的内存数据库运行测试
# ============================================

TEST_DATABASE_URL = "sqlite:///./test_tasks.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """用测试数据库替换生产数据库"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# 挂载依赖注入覆盖
app.dependency_overrides[get_db] = override_get_db

# 创建测试表
Base.metadata.create_all(bind=engine)


@pytest.fixture(autouse=True)
def clean_db():
    """每个测试前清空数据"""
    yield
    with engine.connect() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(table.delete())
        conn.commit()


client = TestClient(app)


# ============================================
# 测试用例
# ============================================


class TestCreateTask:
    def test_create_basic(self):
        """基本创建"""
        resp = client.post("/tasks", json={"title": "买牛奶"})
        assert resp.status_code == 201
        data = resp.json()
        assert data["title"] == "买牛奶"
        assert data["done"] is False
        assert "id" in data

    def test_create_with_description(self):
        """创建带描述的任务"""
        resp = client.post(
            "/tasks", json={"title": "学习 Python", "description": "看完 FastAPI 项目"}
        )
        assert resp.status_code == 201
        assert resp.json()["description"] == "看完 FastAPI 项目"

    def test_create_empty_title_fails(self):
        """标题为空应返回 422"""
        resp = client.post("/tasks", json={"title": ""})
        assert resp.status_code == 422

    def test_create_missing_title_fails(self):
        """缺少标题应返回 422"""
        resp = client.post("/tasks", json={})
        assert resp.status_code == 422


class TestListTasks:
    def test_list_empty(self):
        """空列表"""
        resp = client.get("/tasks")
        assert resp.status_code == 200
        assert resp.json() == {"items": [], "total": 0}

    def test_list_with_data(self):
        """有数据时"""
        client.post("/tasks", json={"title": "t1"})
        client.post("/tasks", json={"title": "t2"})
        resp = client.get("/tasks")
        data = resp.json()
        assert data["total"] == 2
        assert len(data["items"]) == 2

    def test_filter_by_done(self):
        """按完成状态筛选"""
        client.post("/tasks", json={"title": "t1"})
        resp = client.post("/tasks", json={"title": "t2"})
        task_id = resp.json()["id"]
        client.put(f"/tasks/{task_id}", json={"done": True})

        done = client.get("/tasks", params={"done": True})
        assert done.json()["total"] == 1

        not_done = client.get("/tasks", params={"done": False})
        assert not_done.json()["total"] == 1

    def test_pagination(self):
        """分页"""
        for i in range(5):
            client.post("/tasks", json={"title": f"t{i}"})

        page1 = client.get("/tasks", params={"skip": 0, "limit": 2})
        assert len(page1.json()["items"]) == 2

        page2 = client.get("/tasks", params={"skip": 2, "limit": 2})
        assert len(page2.json()["items"]) == 2


class TestGetTask:
    def test_get_existing(self):
        """获取存在的任务"""
        create = client.post("/tasks", json={"title": "test"}).json()
        resp = client.get(f"/tasks/{create['id']}")
        assert resp.status_code == 200
        assert resp.json()["title"] == "test"

    def test_get_not_found(self):
        """获取不存在的任务"""
        resp = client.get("/tasks/99999")
        assert resp.status_code == 404
        assert "不存在" in resp.json()["detail"]


class TestUpdateTask:
    def test_update_title(self):
        """更新标题"""
        task = client.post("/tasks", json={"title": "old"}).json()
        resp = client.put(f"/tasks/{task['id']}", json={"title": "new"})
        assert resp.status_code == 200
        assert resp.json()["title"] == "new"

    def test_update_done(self):
        """标记完成"""
        task = client.post("/tasks", json={"title": "test"}).json()
        resp = client.put(f"/tasks/{task['id']}", json={"done": True})
        assert resp.json()["done"] is True

    def test_partial_update(self):
        """局部更新 — 只传 done，title 不变"""
        task = client.post("/tasks", json={"title": "test", "description": "desc"}).json()
        client.put(f"/tasks/{task['id']}", json={"done": True})
        updated = client.get(f"/tasks/{task['id']}").json()
        assert updated["title"] == "test"  # title 没变
        assert updated["done"] is True     # done 变了

    def test_update_not_found(self):
        """更新不存在的任务"""
        resp = client.put("/tasks/99999", json={"title": "new"})
        assert resp.status_code == 404


class TestDeleteTask:
    def test_delete_existing(self):
        """删除存在的任务"""
        task = client.post("/tasks", json={"title": "test"}).json()
        resp = client.delete(f"/tasks/{task['id']}")
        assert resp.status_code == 204

        # 确认已删除
        get = client.get(f"/tasks/{task['id']}")
        assert get.status_code == 404

    def test_delete_not_found(self):
        """删除不存在的任务"""
        resp = client.delete("/tasks/99999")
        assert resp.status_code == 404
