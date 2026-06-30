"""
第四课：Python 独有特性 — Go/Java 没有的利器
重点：装饰器、生成器、上下文管理器、魔术方法
"""

# ============================================
# 1. 装饰器 (@decorator) — 类似 Go 的 middleware
# ============================================
# Go 中间件：func(next http.Handler) http.Handler { ... }
# Python 装饰器：本质上是一个接收函数、返回函数的函数


def timer(func):
    """测量函数执行时间的装饰器"""
    import time

    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"[计时] {func.__name__} 耗时: {elapsed:.4f}秒")
        return result

    return wrapper


# 使用 @ 语法 — 相当于 say_hello = timer(say_hello)
@timer
def say_hello(name: str):
    import time
    time.sleep(0.1)  # 模拟耗时操作
    return f"Hello, {name}!"


print(say_hello("海飞"))


# 带参数的装饰器
def retry(max_attempts: int = 3):
    """失败重试装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts:
                        raise
                    print(f"[重试] {func.__name__} 第{attempt}次失败: {e}")
            return None
        return wrapper
    return decorator


@retry(max_attempts=3)
def unstable_api(url: str):
    import random
    if random.random() < 0.7:  # 70% 概率失败
        raise ConnectionError(f"连接 {url} 失败")
    return f"成功获取 {url}"


print(unstable_api("http://example.com"))


# 多个装饰器叠加 — 从下往上执行（像洋葱）
def bold(func):
    def wrapper():
        return f"<b>{func()}</b>"
    return wrapper


def italic(func):
    def wrapper():
        return f"<i>{func()}</i>"
    return wrapper


@bold
@italic
def hello():
    return "Hello"


print(hello())  # <b><i>Hello</i></b>


# 实际应用场景：Flask/FastAPI 路由、权限校验、缓存、日志、事务

# ============================================
# 2. 生成器 (yield) — 惰性求值，Go 没有等效
# ============================================
# Go：func gen() chan int { ch := make(chan int); go func() { ... close(ch) }; return ch }
# Python 用 yield 更简洁


def count_up_to(limit: int):
    """生成 1 到 limit 的数字 — 每次 yield 返回一个值，之后恢复执行"""
    n = 1
    while n <= limit:
        yield n  # 类似 return，但函数状态被保存
        n += 1
    # 函数结束会抛出 StopIteration


# 用 for 遍历生成器
for num in count_up_to(5):
    print(f"  yield: {num}")


# 斐波那契数列 — 生成器优雅表达无限序列
def fibonacci():
    a, b = 0, 1
    while True:  # 无限序列！
        yield a
        a, b = b, a + b


fib = fibonacci()
first_10 = [next(fib) for _ in range(10)]
print(f"斐波那契前10项: {first_10}")


# 生成器推导式 — 小括号，惰性计算
# Go: 没有直接等价
squares_gen = (x * x for x in range(10))  # 生成器表达式，不是列表
print(f"生成器类型: {type(squares_gen)}")
print(f"sum of squares: {sum(squares_gen)}")

# 对比列表推导式：列表直接创建完整列表，生成器边用边算
import sys

list_comp = [x * x for x in range(10000)]
gen_expr = (x * x for x in range(10000))

print(f"列表推导式内存: {sys.getsizeof(list_comp)} bytes")
print(f"生成器表达式内存: {sys.getsizeof(gen_expr)} bytes")


# yield from — 委托给另一个生成器
def flatten(nested):
    for item in nested:
        if isinstance(item, (list, tuple)):
            yield from flatten(item)  # 递归展开
        else:
            yield item


nested = [1, [2, [3, 4], 5], 6]
flat = list(flatten(nested))
print(f"展平嵌套列表: {flat}")


# 实际应用场景：处理大文件（不需要一次读入内存）、无限数据流、管道处理
# Go 背景理解：yield ≈ 一个有状态的 channel，自动处理 close 和 range

# ============================================
# 3. 上下文管理器 (with 语句) — 比 defer 更精确
# ============================================
# Go: f, err := os.Open("file")
#      if err != nil { return }
#      defer f.Close()
#
# Python with 语句：进入时执行 __enter__，退出时执行 __exit__（无论是否异常）

# 方法1：使用 with + 内置上下文管理器
print("\n--- 上下文管理器 ---")

with open("01-syntax/01_hello_python.py", "r") as f:
    first_line = f.readline().strip()

print(f"文件第一行: {first_line}")


# 方法2：自己实现上下文管理器（__enter__ 和 __exit__）
class DatabaseConnection:
    def __enter__(self):
        print("[连接] 打开数据库连接")
        return self  # 返回的对象被 with ... as 捕获

    def __exit__(self, exc_type, exc_val, exc_tb):
        # exc_type 异常类型，没有异常时为 None
        if exc_type:
            print(f"[回滚] 发生异常: {exc_val}")
        else:
            print("[提交] 没有异常，提交事务")
        print("[关闭] 关闭数据库连接")
        # 返回 False 表示不吞异常，True 表示吞掉异常
        return False

    def query(self, sql: str):
        print(f"[查询] 执行: {sql}")
        # 模拟可能失败
        if "FAIL" in sql:
            raise RuntimeError("查询失败")


# 正常流程
with DatabaseConnection() as db:
    db.query("SELECT * FROM users")

print("--- 分割线 ---")

# 异常流程
try:
    with DatabaseConnection() as db:
        db.query("SELECT FAIL FROM users")
except RuntimeError as e:
    print(f"捕获到异常: {e}")


# 方法3：用 @contextmanager 装饰器（更简洁）
from contextlib import contextmanager


@contextmanager
def transaction(commit: bool = True):
    """用生成器实现上下文管理器"""
    print("[事务] 开始")
    try:
        yield  # with 块的内容在这里执行
    except Exception as e:
        print(f"[事务] 回滚: {e}")
        raise  # 重新抛出
    else:
        if commit:
            print("[事务] 提交")
        else:
            print("[事务] 回滚（手动指定）")


# 使用
with transaction():
    print("  执行业务逻辑...")


# 嵌套多个上下文管理器（同时打开多个资源）
with (
    open("/dev/null", "w") as f1,
    open("/dev/null", "w") as f2,
):
    f1.write("hello")
    f2.write("world")

print("多个文件已安全关闭")


# ============================================
# 4. 魔术方法 (Magic Methods) — Python 的对象协议
# ============================================
# Go 没有等效机制。Python 通过 __xxx__ 方法实现运算符重载、容器行为等


class Vector:
    """二维向量，演示常用魔术方法"""

    def __init__(self, x: float, y: float):  # 构造函数
        self.x = x
        self.y = y

    def __str__(self) -> str:  # print() / str() 调用，用户友好
        return f"Vector({self.x}, {self.y})"

    def __repr__(self) -> str:  # repr() 调用，调试友好
        return f"Vector(x={self.x!r}, y={self.y!r})"

    def __add__(self, other: "Vector") -> "Vector":  # +
        if not isinstance(other, Vector):
            return NotImplemented
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vector") -> "Vector":  # -
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> "Vector":  # *
        return Vector(self.x * scalar, self.y * scalar)

    def __abs__(self) -> float:  # abs()
        return (self.x ** 2 + self.y ** 2) ** 0.5

    def __eq__(self, other: object) -> bool:  # ==
        if not isinstance(other, Vector):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __bool__(self) -> bool:  # bool() / if 判断
        return self.x != 0 or self.y != 0

    def __getitem__(self, index: int) -> float:  # v[0]
        if index == 0:
            return self.x
        if index == 1:
            return self.y
        raise IndexError(index)

    def __len__(self) -> int:  # len()
        return 2


v1 = Vector(3, 4)
v2 = Vector(1, 2)

print(f"str: {str(v1)}")
print(f"repr: {repr(v1)}")
print(f"v1 + v2 = {v1 + v2}")
print(f"v1 * 3 = {v1 * 3}")
print(f"abs(v1) = {abs(v1)}")
print(f"v1 == Vector(3, 4): {v1 == Vector(3, 4)}")
print(f"bool(Vector(0,0)): {bool(Vector(0, 0))}")
print(f"v1[0] = {v1[0]}, v1[1] = {v1[1]}")


# 常用魔术方法一览：
# __init__    构造函数
# __str__     print友好
# __repr__    调试友好
# __add__/__sub__/__mul__/__truediv__  算术运算符
# __eq__/__lt__/__gt__  比较运算符
# __getitem__/__setitem__/__len__  容器行为
# __enter__/__exit__  上下文管理器
# __iter__/__next__   迭代器
# __call__    使对象可调用（像函数）
# __bool__    bool() / if 判断


# __call__ 的妙用 — 对象可以当函数用
class Multiplier:
    def __init__(self, factor: float):
        self.factor = factor

    def __call__(self, x: float) -> float:
        return x * self.factor


double = Multiplier(2)
triple = Multiplier(3)

print(f"double(10) = {double(10)}")   # 对象当函数用！
print(f"triple(10) = {triple(10)}")


# ============================================
# 总结：Go/Java 开发者需要强记的 Python 差异
# ============================================
# ⭐ 装饰器 ≈ Go 的 middleware / Java 的 AOP 注解
# ⭐ 生成器  ≈ Go 没有等效，最接近的是 channel goroutine
# ⭐ with    ≈ Go 的 defer，但更精确（有 __enter__/__exit__）
# ⭐ __xxx__ ≈ Java 的接口方法重载 / Go 的 interface 方法
# ⭐ 推导式  ≈ 别人 10 行你 1 行


if __name__ == "__main__":
    print("\n=== 第四课完成 ===")
